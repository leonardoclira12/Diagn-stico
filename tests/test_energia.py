"""Desligamentos inesperados e oscilação do carregador."""
from diagnostico import analise
from diagnostico.analise import ATENCAO, FALHA, OK
from diagnostico.coletores import bateria, energia

ZERADO = {"bugcheck": "0", "botao": "0", "longo": "false", "suspensao": "0"}


def test_classificacao_kernel_power_41():
    assert energia.classificar_windows(ZERADO) == "energia"
    assert energia.classificar_windows(dict(ZERADO, bugcheck="209")) == "tela_azul"
    assert energia.classificar_windows(dict(ZERADO, botao="133")) == "botao"
    assert energia.classificar_windows(dict(ZERADO, longo="true")) == "botao"
    assert energia.classificar_windows(dict(ZERADO, suspensao="5")) == "suspensao"


def test_caso_real_notebook_com_quedas_de_energia():
    """Mesmo padrão de um notebook real: 6 quedas com tudo zerado e uma durante a suspensão."""
    quedas = [dict(ZERADO, quando=f"2026-11-0{i} 10:00") for i in range(1, 7)]
    quedas.append(dict(ZERADO, quando="2026-10-26 09:32", suspensao="5"))
    e = energia.interpretar_windows({"lido": True, "quedas": quedas, "normais": 25})
    assert e["contagem"]["energia"] == 6
    assert e["contagem"]["suspensao"] == 1
    assert e["quedas"][0]["quando"] == "2026-11-06 10:00"  # mais recente primeiro
    achados = analise.analisar_energia(e)
    assert achados[0]["nivel"] == FALHA
    assert "2026-11-06" in achados[0]["detalhe"]


def test_objeto_unico_do_powershell_vira_lista():
    e = energia.interpretar_windows({"lido": True, "quedas": dict(ZERADO, quando="2026-11-09 07:52"), "normais": 3})
    assert e["contagem"]["energia"] == 1
    assert analise.analisar_energia(e)[0]["nivel"] == ATENCAO


def test_sem_quedas_fica_ok():
    e = energia.interpretar_windows({"lido": True, "quedas": [], "normais": 10})
    assert analise.analisar_energia(e)[0]["nivel"] == OK
    assert energia.interpretar_windows({}) is None


def test_mac_previous_shutdown_cause():
    saida = """Timestamp               Ty Process[PID:TID]
2026-11-10 08:01:02.111 Df kernel[0:0] Previous shutdown cause: 5
2026-11-12 14:20:00.000 Df kernel[0:0] Previous shutdown cause: -95
2026-11-13 09:00:00.000 Df kernel[0:0] Previous shutdown cause: 3
2026-11-14 09:00:00.000 Df kernel[0:0] Previous shutdown cause: 0"""
    e = energia.interpretar_mac(saida)
    assert e["desligamentos_normais"] == 1
    assert e["contagem"]["temperatura"] == 1
    assert e["contagem"]["botao"] == 1
    assert e["contagem"]["energia"] == 1
    titulos = [a["titulo"] for a in analise.analisar_energia(e)]
    assert "Desligamentos por superaquecimento" in titulos


def _entrada(ac, segundos, quando, tipo="Active"):
    return (f'<UsageEntry LocalTimestamp="{quando}" Duration="{int(segundos * 1e7)}" Ac="{ac}" '
            f'EntryType="{tipo}" />')


def test_oscilacao_do_carregador():
    entradas = [
        _entrada(1, 3600, "2026-11-23T14:00:00"),
        _entrada(0, 4, "2026-11-23T15:03:37"),      # piscou para a bateria por 4 s
        _entrada(1, 2, "2026-11-23T15:03:42"),      # voltou para a tomada por 2 s
        _entrada(0, 1100, "2026-11-23T15:03:44"),   # desconectado de verdade
        _entrada(1, 600, "2026-11-23T16:00:00"),
        _entrada(0, 30000, "2026-11-23T17:00:00", "Suspend"),  # suspensão não conta
    ]
    xml = "<BatteryReport><RecentUsage>" + "".join(entradas) + "</RecentUsage></BatteryReport>"
    r = bateria.interpretar_uso_recente(xml)
    assert r["oscilacoes"] == 2
    assert r["oscilacao_ultima"] == "2026-11-23 15:03"


def test_regra_do_carregador():
    base = {"presente": True, "oscilacoes": 11, "oscilacao_ultima": "2026-11-27 11:28"}
    assert analise.analisar_carregador(base)["nivel"] == ATENCAO
    assert analise.analisar_carregador(dict(base, oscilacoes=1))["nivel"] == OK
    assert analise.analisar_carregador({"presente": False}) is None


def test_eventos_nao_duplica_desligamento_quando_ha_energia():
    ev = {"desligamentos": {"n": 2, "ultimo": "2026-11-09 07:52"}}
    assert any("Desligamentos" in a["titulo"] for a in analise.analisar_eventos(ev))
    assert not any("Desligamentos" in a["titulo"] for a in analise.analisar_eventos(ev, com_energia=True))
