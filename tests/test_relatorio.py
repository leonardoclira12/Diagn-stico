"""Relatório em HTML e em texto."""
from datetime import datetime

from diagnostico import relatorio


def test_html_tem_nota_problemas_e_escapa_texto(dados, tmp_path):
    dados["cpu"]["uso_percent"] = 95
    dados["processos"]["por_cpu"][0]["nome"] = "<script>alert(1)</script>.exe"
    pagina = relatorio.gerar_html(dados, agora=datetime(2026, 11, 30, 14, 5))
    assert pagina.startswith("<!doctype html>")
    assert "CRÍTICO" in pagina
    assert "CPU saturada" in pagina
    assert "30/11/2026 às 14:05" in pagina
    assert "<script>alert" not in pagina          # nada do sistema vira código na página
    assert "&lt;script&gt;" in pagina
    assert "INVENTÁRIO" in pagina                 # detalhes técnicos
    assert "DIAGNÓSTICO DE LENTIDÃO" not in pagina  # a lista vira cartões, não texto repetido


def test_salvar_arquivo_escolhe_formato_pela_extensao(dados, tmp_path):
    html = relatorio.salvar_arquivo(dados, str(tmp_path / "r.html"))
    txt = relatorio.salvar_arquivo(dados, str(tmp_path / "r.txt"))
    assert open(html, encoding="utf-8").read().startswith("<!doctype html>")
    assert open(txt, encoding="utf-8").read().startswith("RELATÓRIO DE DIAGNÓSTICO")


def test_resumo_para_chamado(dados):
    dados["hardware"] = {"fabricante": "LENOVO", "modelo": "82UL", "serie": "PE0ABC12"}
    dados["memoria"]["ram_uso_percent"] = 92
    texto = relatorio.resumo_chamado(dados, agora=datetime(2026, 11, 30, 9, 30))
    linhas = texto.splitlines()
    assert linhas[0] == "DIAGNÓSTICO DO COMPUTADOR PC-TESTE - 30/11/2026 09:30"
    assert "Equipamento: LENOVO 82UL · S/N PE0ABC12" in texto
    assert "Nota geral: CRÍTICO" in texto
    assert "- [CRÍTICO] Pouca memória RAM livre:" in texto
    assert "Sugestão:" in texto
    assert "[OK]" not in texto  # só os problemas


def test_resumo_sem_problemas(dados):
    assert "Nenhum problema encontrado." in relatorio.resumo_chamado(dados)
