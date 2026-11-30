"""Temperaturas e redução de velocidade por calor."""
from diagnostico import analise
from diagnostico.analise import ATENCAO, FALHA, OK
from diagnostico.coletores import temperatura


def test_zona_com_valor_fixo_do_firmware_e_ignorada():
    """Caso real: notebook Lenovo que sempre informa 301 K (27,85 °C)."""
    t = temperatura.interpretar_windows({"lido": True, "zonas": {"nome": "\\_TZ.TZ00", "dk": 3010, "k": 301, "limite": 100}})
    assert t["zonas"][0]["nome"] == "TZ00"
    assert t["zonas"][0]["fixo"] is True
    assert t["limite_velocidade_pct"] == 100
    achados = analise.analisar_temperatura(t)
    assert [a["nivel"] for a in achados] == [OK]


def test_zona_quente_e_throttling():
    t = temperatura.interpretar_windows({"lido": True, "zonas": [
        {"nome": "\\_TZ.CPUZ", "dk": 3631, "limite": 65},   # 90 °C, processador a 65%
        {"nome": "\\_TZ.TZ01", "dk": 3231, "limite": 100},
    ]})
    assert t["limite_velocidade_pct"] == 65
    niveis = {a["titulo"]: a["nivel"] for a in analise.analisar_temperatura(t)}
    assert niveis["Processador reduzindo a velocidade por calor"] == FALHA
    assert niveis["Placa/processador quente"] == ATENCAO


def test_gpu_usa_limite_do_driver():
    t = {"zonas": [], "limite_velocidade_pct": None,
         "gpus": [{"nome": "NVIDIA GeForce RTX 3060", "temp_c": 78.0, "temp_alerta_c": 75.0, "temp_max_c": 93.0}]}
    assert analise.analisar_temperatura(t)[0]["nivel"] == ATENCAO
    t["gpus"][0]["temp_c"] = 90.0
    assert analise.analisar_temperatura(t)[0]["nivel"] == FALHA


def test_nvidia_smi():
    gpus = temperatura.interpretar_nvidia_smi("NVIDIA GeForce GTX 1650, 61\n")
    assert gpus[0]["nome"] == "NVIDIA GeForce GTX 1650"
    assert gpus[0]["temp_c"] == 61.0
    assert temperatura.interpretar_nvidia_smi("No devices were found") == []


def test_mac_pmset_therm():
    saida = "Note: No thermal warning level has been recorded\nCPU_Scheduler_Limit \t= 100\nCPU_Speed_Limit \t= 80\n"
    t = temperatura.interpretar_pmset_therm(saida)
    assert t["freio"] == {"limite_pct": 80, "motivos": ["calor"]}
    assert analise.analisar_temperatura(t)[0]["nivel"] == ATENCAO
    assert temperatura.interpretar_pmset_therm("Note: No CPU power status has been recorded")["freio"] is None


def test_sem_sensor_nao_gera_achado():
    assert analise.analisar_temperatura({"zonas": [], "limite_velocidade_pct": None, "gpus": []}) == []
    assert analise.analisar_temperatura(None) == []


def test_freio_do_processador_por_energia_nao_e_problema():
    """Caso real deste notebook: limitado a 90% por limite de energia (bit 2), zona térmica parada em 27,85 °C."""
    t = temperatura.interpretar_windows({"lido": True, "zonas": {"nome": "\\_TZ.TZ00", "dk": 3010, "limite": 100},
                                         "freio": {"limite": 90, "motivos": 2, "desempenho": 201}})
    assert t["freio"] == {"limite_pct": 90, "motivos": ["energia"]}
    assert [a["nivel"] for a in analise.analisar_temperatura(t)] == [OK]


def test_freio_do_processador_por_calor_mesmo_com_zona_parada():
    t = temperatura.interpretar_windows({"lido": True, "zonas": {"nome": "\\_TZ.TZ00", "dk": 3010, "limite": 100},
                                         "freio": {"limite": 62, "motivos": 3}})
    assert t["freio"]["motivos"] == ["calor", "energia"]
    achado = analise.analisar_temperatura(t)[0]
    assert achado["titulo"] == "Processador freado por calor"
    assert achado["nivel"] == FALHA
    assert "62%" in achado["detalhe"]


def test_resumo_do_freio_no_monitoramento():
    amostras = [(90, 2)] * 6 + [(55, 3)] * 4   # 40% do tempo freado por calor, chegando a 55%
    r = temperatura.resumir_amostras_freio(amostras)
    assert r == {"amostras": 10, "calor_tempo_pct": 40, "calor_limite_min": 55, "energia_tempo_pct": 100,
                 "limite_min": 55}
    assert temperatura.resumir_amostras_freio([]) is None


def test_regra_do_monitoramento_com_calor():
    base = {"duracao_s": 60, "cpu_media": 80, "cpu_pico": 100, "cpu_tempo_saturada_pct": 5, "ram_media": 40,
            "ram_pico": 50, "ram_tempo_alta_pct": 0, "disco_media_mb_s": 1, "disco_pico_mb_s": 2, "top_cpu": [],
            "top_ram": []}
    def titulo_nivel(freio):
        return {a["titulo"]: a["nivel"] for a in analise.analisar_monitor(dict(base, freio=freio))}
    assert titulo_nivel({"calor_tempo_pct": 40, "calor_limite_min": 55})[
        "Processador freado por calor durante o monitoramento"] == FALHA
    assert titulo_nivel({"calor_tempo_pct": 10, "calor_limite_min": 80})["Freio por calor durante o monitoramento"] == ATENCAO
    assert titulo_nivel({"calor_tempo_pct": 0, "calor_limite_min": None})["Calor no monitoramento"] == OK
    assert "Calor no monitoramento" not in titulo_nivel(None)
