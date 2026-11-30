"""Histórico de diagnósticos e comparação antes/depois."""
from datetime import datetime

from diagnostico import analise, historico


def _registrar(dados, arquivo, dia):
    achados = analise.analisar(dados)
    return historico.registrar(dados, achados, analise.resumo_nota(achados), arquivo=arquivo,
                               agora=datetime(2026, 11, dia, 10, 0))


def test_registra_e_compara_antes_e_depois(dados, tmp_path):
    arq = str(tmp_path / "sub" / "historico.json")
    dados["disco"][0].update(uso_percent=96, livre_gb=10)   # antes: disco cheio
    antes = _registrar(dados, arq, 1)
    dados["disco"][0].update(uso_percent=60, livre_gb=190)  # depois da limpeza
    depois = _registrar(dados, arq, 2)

    lista = historico.carregar(arq)
    assert len(lista) == 2
    comp = historico.comparar(lista[0], lista[1])
    assert comp["delta"] == depois["pontuacao"] - antes["pontuacao"] > 0
    assert comp["resolvidos"] == ["Disco C:\\ quase cheio"]
    assert comp["novos"] == []
    texto = "".join(t for t, _ in historico.linhas_historico(lista))
    assert "Resolvido: Disco C:\\ quase cheio" in texto


def test_limite_de_registros(dados, tmp_path, monkeypatch):
    monkeypatch.setattr(historico, "LIMITE", 3)
    arq = str(tmp_path / "h.json")
    for dia in range(1, 6):
        _registrar(dados, arq, dia)
    lista = historico.carregar(arq)
    assert len(lista) == 3
    assert lista[0]["data"].startswith("2026-11-03")


def test_arquivo_corrompido_nao_quebra(tmp_path):
    arq = tmp_path / "h.json"
    arq.write_text("{isso não é json", encoding="utf-8")
    assert historico.carregar(str(arq)) == []
    assert historico.carregar(str(tmp_path / "nao-existe.json")) == []


def test_filtra_pelo_computador():
    lista = [{"host": "A"}, {"host": "B"}, {"host": "A"}]
    assert len(historico.do_computador(lista, "A")) == 2
