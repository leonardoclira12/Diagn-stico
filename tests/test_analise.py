"""Testes das regras de diagnóstico (diagnostico/analise.py)."""
from diagnostico import analise
from diagnostico.analise import ATENCAO, FALHA, OK


def niveis(achados):
    return {a["titulo"]: a["nivel"] for a in achados}


def test_computador_saudavel_tem_nota_100(dados):
    achados = analise.analisar(dados)
    nota = analise.resumo_nota(achados)
    assert nota["titulo"] == "SAUDÁVEL"
    assert nota["pontuacao"] == 100
    assert all(a["nivel"] == OK for a in achados)


def test_cpu_limites(dados):
    procs = dados["processos"]
    assert analise.analisar_cpu({"uso_percent": 69.9}, procs)["nivel"] == OK
    assert analise.analisar_cpu({"uso_percent": 70}, procs)["nivel"] == ATENCAO
    saturada = analise.analisar_cpu({"uso_percent": 95}, procs)
    assert saturada["nivel"] == FALHA
    assert "app.exe" in saturada["detalhe"]


def test_memoria_critica_por_pouco_espaco_livre(dados):
    mem = dict(dados["memoria"], ram_uso_percent=70, ram_livre_gb=0.8)
    assert analise.analisar_memoria(mem, dados["processos"])["nivel"] == FALHA


def test_disco_quase_cheio_e_pouco_espaco():
    cheio = analise.analisar_discos([{"ponto": "C:\\", "uso_percent": 96, "livre_gb": 20}])
    pouco = analise.analisar_discos([{"ponto": "C:\\", "uso_percent": 86, "livre_gb": 60}])
    pouco_gb = analise.analisar_discos([{"ponto": "C:\\", "uso_percent": 50, "livre_gb": 4}])
    assert cheio[0]["nivel"] == FALHA
    assert pouco[0]["nivel"] == ATENCAO
    assert pouco_gb[0]["nivel"] == FALHA


def test_hd_mecanico_gera_alerta():
    achados = analise.analisar_discos_fisicos([{"nome": "WD Blue", "tipo": "HD", "saude": "Saudável"}])
    assert any(a["nivel"] == ATENCAO and "HD mecânico" in a["titulo"] for a in achados)


def test_bateria_por_saude():
    base = {"presente": True, "percent": 80, "ciclos": 300}
    assert analise.analisar_bateria(dict(base, saude_pct=91))["nivel"] == OK
    assert analise.analisar_bateria(dict(base, saude_pct=75))["nivel"] == ATENCAO
    assert analise.analisar_bateria(dict(base, saude_pct=55))["nivel"] == FALHA
    assert analise.analisar_bateria({"presente": False}) is None


def test_rede_sem_internet_e_latencia():
    sem = {"internet": False, "alvos": [], "dns": {"falhas": 3, "total": 3, "medio_ms": None}}
    assert analise.analisar_rede(sem)[0]["nivel"] == FALHA
    lenta = {"internet": True,
             "alvos": [{"medio_ms": 350, "max_ms": 500, "tentativas": 4, "falhas": 0}],
             "dns": {"falhas": 0, "total": 3, "medio_ms": 30}}
    assert niveis(analise.analisar_rede(lenta))["Latência de rede muito alta"] == FALHA


def test_eventos_tela_azul_e_falha():
    e = {"falhas_sistema": {"n": 1, "ultimo": "2026-11-01 10:00"}, "desligamentos": {"n": 0},
         "disco": {"n": 0}, "travamentos": {"n": 0}}
    achados = analise.analisar_eventos(e)
    assert achados[0]["nivel"] == FALHA
    assert "2026-11-01" in achados[0]["detalhe"]


def test_inicializacao_limites():
    assert analise.analisar_inicializacao([{}] * 9)["nivel"] == OK
    assert analise.analisar_inicializacao([{}] * 10)["nivel"] == ATENCAO
    assert analise.analisar_inicializacao([{}] * 20)["nivel"] == FALHA


def test_achados_ordenados_por_gravidade(dados):
    dados["cpu"]["uso_percent"] = 95
    dados["memoria"]["ram_uso_percent"] = 85
    achados = analise.analisar(dados)
    ordem = [a["nivel"] for a in achados]
    assert ordem == sorted(ordem, key=lambda n: {FALHA: 0, ATENCAO: 1, OK: 2}[n])


def test_pontuacao_respeita_faixas():
    def nota(falhas, atencoes):
        achados = [{"nivel": FALHA}] * falhas + [{"nivel": ATENCAO}] * atencoes + [{"nivel": OK}]
        return analise.resumo_nota(achados)

    assert 60 <= nota(0, 1)["pontuacao"] <= 89
    assert 60 <= nota(0, 20)["pontuacao"] <= 89
    assert nota(1, 0)["pontuacao"] <= 59
    assert nota(5, 5)["pontuacao"] >= 10
    assert nota(1, 0)["titulo"] == "CRÍTICO"


def test_todo_achado_tem_area(dados):
    """Cada achado diz a qual página pertence (usado nos alertas do menu lateral)."""
    dados["bateria"] = {"presente": True, "percent": 50, "saude_pct": 50}
    dados["rede"] = {"internet": False, "alvos": [], "dns": {"falhas": 1, "total": 1, "medio_ms": None}}
    for a in analise.analisar(dados):
        assert a.get("area"), a["titulo"]
