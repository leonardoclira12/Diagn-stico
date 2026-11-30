"""Testes das funções que interpretam a saída do sistema (sem rodar comandos de verdade)."""
from diagnostico import monitor
from diagnostico.coletores import _exec, bateria, eventos, hardware

import pytest


def test_interpretar_json_ignora_lixo_antes():
    assert _exec.interpretar_json('aviso qualquer\r\n{"a": 1}') == {"a": 1}
    assert _exec.interpretar_json("") is None
    assert _exec.interpretar_json("sem json") is None


def test_lista_normaliza_objeto_unico():
    assert _exec.lista(None) == []
    assert _exec.lista({"x": 1}) == [{"x": 1}]
    assert _exec.lista([1, 2]) == [1, 2]


def test_relatorio_bateria_windows():
    xml = """<?xml version="1.0"?><BatteryReport xmlns="http://schemas.microsoft.com/battery/2012">
      <Batteries><Battery><DesignCapacity>38000</DesignCapacity><FullChargeCapacity>34530</FullChargeCapacity>
      <CycleCount>291</CycleCount></Battery></Batteries></BatteryReport>"""
    r = bateria.interpretar_relatorio_windows(xml)
    assert r == {"capacidade_projeto_mwh": 38000, "capacidade_atual_mwh": 34530, "ciclos": 291}


def test_eventos_windows():
    r = eventos.interpretar_windows({"lido": True, "desligamentos": {"n": 2, "ultimo": "2026-11-09 07:52"}})
    assert r["desligamentos"] == {"n": 2, "ultimo": "2026-11-09 07:52"}
    assert r["falhas_sistema"] == {"n": 0, "ultimo": None}
    assert eventos.interpretar_windows({}) is None


def test_hardware_windows_um_pente_e_uma_gpu():
    d = {"lido": True, "fabricante": "LENOVO", "modelo": "82UL", "ram": {"gb": 8, "mhz": 3200, "tipo": 26},
         "gpus": {"nome": "Intel(R) UHD Graphics", "driver": "1.0", "data": "2020-01-01"}}
    r = hardware.interpretar_windows(d)
    assert r["ram_modulos"] == [{"gb": 8, "mhz": 3200, "tipo": "DDR4"}]
    assert r["gpus"][0]["anos"] > 5


@pytest.mark.parametrize("texto,segundos", [("90", 90), ("2 min", 120), ("1h", 3600), ("30 segundos", 30)])
def test_parse_duracao(texto, segundos):
    assert monitor.parse_duracao(texto) == segundos


@pytest.mark.parametrize("texto", ["3", "2 horas", "abc", "10 dias"])
def test_parse_duracao_invalida(texto):
    with pytest.raises(ValueError):
        monitor.parse_duracao(texto)
