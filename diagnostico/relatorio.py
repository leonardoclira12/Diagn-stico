"""Exporta o diagnóstico: arquivo de texto (.txt), página HTML (.html) e resumo curto para chamado."""
import html
import math
import os
from datetime import datetime

from . import __version__, analise, apresentacao

CORES = {"ok": "#1f883d", "atencao": "#b7791f", "falha": "#cf222e", "neutro": "#6e7781"}
ROTULO = {"falha": "Crítico", "atencao": "Atenção", "ok": "OK"}


def gerar_texto(dados):
    cabecalho = f"RELATÓRIO DE DIAGNÓSTICO - {datetime.now():%d/%m/%Y %H:%M:%S}\n{'=' * 60}\n"
    return cabecalho + apresentacao.montar_texto(dados)


def salvar(dados, pasta="relatorios"):
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, f"diagnostico_{datetime.now():%Y%m%d_%H%M%S}.txt")
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(gerar_texto(dados))
    return caminho


def salvar_arquivo(dados, caminho):
    """Salva em .html ou .txt conforme a extensão escolhida."""
    conteudo = gerar_html(dados) if caminho.lower().endswith((".html", ".htm")) else gerar_texto(dados)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(conteudo)
    return caminho


# ---------------------------------------------------------------- resumo para chamado
def _computador(d):
    h = d.get("hardware") or {}
    s = d["sistema"]
    marca = " ".join(x for x in (h.get("fabricante"), h.get("modelo")) if x)
    serie = f" · S/N {h['serie']}" if h.get("serie") else ""
    return s["host"], (marca + serie).strip(" ·")


def resumo_chamado(dados, agora=None):
    """Texto curto para colar em um chamado de suporte: computador, nota e só os problemas."""
    agora = agora or datetime.now()
    achados = analise.analisar(dados)
    nota = analise.resumo_nota(achados)
    s, c, m = dados["sistema"], dados["cpu"], dados["memoria"]
    host, maquina = _computador(dados)
    linhas = [f"DIAGNÓSTICO DO COMPUTADOR {host} - {agora:%d/%m/%Y %H:%M}"]
    if maquina:
        linhas.append(f"Equipamento: {maquina}")
    linhas.append(f"Sistema: {s['so']} {s['versao_so']} · {c['modelo']} · {m['ram_total_gb']} GB de RAM")
    linhas.append(f"Nota geral: {nota['titulo']} ({nota['pontuacao']}/100) - {apresentacao.descrever_nota(nota)}")
    problemas = [a for a in achados if a["nivel"] != "ok"]
    linhas.append("")
    if not problemas:
        linhas.append("Nenhum problema encontrado.")
    else:
        linhas.append("Problemas encontrados:")
        for a in problemas:
            linhas.append(f"- [{ROTULO[a['nivel']].upper()}] {a['titulo']}: {a['detalhe']}")
            if a["sugestao"]:
                linhas.append(f"  Sugestão: {a['sugestao']}")
    linhas.append("")
    linhas.append(f"Gerado pelo Diagnóstico v{__version__}.")
    return "\n".join(linhas)


# ---------------------------------------------------------------- HTML
def _anel_svg(valor, cor, tamanho=132):
    r = tamanho / 2 - 10
    circ = 2 * math.pi * r
    cheio = circ * max(0, min(valor, 100)) / 100
    meio = tamanho / 2
    return (f'<svg width="{tamanho}" height="{tamanho}" viewBox="0 0 {tamanho} {tamanho}" role="img" '
            f'aria-label="Nota {valor} de 100">'
            f'<circle cx="{meio}" cy="{meio}" r="{r:.1f}" fill="none" stroke="#e5e7eb" stroke-width="12"/>'
            f'<circle cx="{meio}" cy="{meio}" r="{r:.1f}" fill="none" stroke="{cor}" stroke-width="12" '
            f'stroke-linecap="round" stroke-dasharray="{cheio:.1f} {circ:.1f}" transform="rotate(-90 {meio} {meio})"/>'
            f'<text x="{meio}" y="{meio + 4}" text-anchor="middle" font-size="34" font-weight="700" fill="#111827">{valor}</text>'
            f'<text x="{meio}" y="{meio + 24}" text-anchor="middle" font-size="12" fill="#6b7280">de 100</text></svg>')


def _linhas_para_html(linhas):
    partes = []
    for texto, tag in linhas:
        t = html.escape(texto)
        partes.append(f'<span class="{tag}">{t}</span>' if tag else t)
    return "".join(partes)


CSS = """
:root{--laranja:#ff5a1f;--texto:#111827;--suave:#6b7280;--borda:#e5e7eb;--fundo:#f6f7f9}
*{box-sizing:border-box}body{margin:0;font-family:"Segoe UI",system-ui,-apple-system,Helvetica,Arial,sans-serif;
color:var(--texto);background:var(--fundo);line-height:1.5}
.pagina{max-width:960px;margin:0 auto;padding:32px 20px}
header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid var(--laranja);
padding-bottom:12px;margin-bottom:24px;gap:12px;flex-wrap:wrap}
header h1{margin:0;font-size:26px}header h1 span{color:var(--laranja)}header p{margin:0;color:var(--suave)}
.topo{display:grid;grid-template-columns:auto 1fr;gap:24px;align-items:center;background:#fff;border:1px solid var(--borda);
border-radius:12px;padding:20px;margin-bottom:24px}
.topo h2{margin:0 0 4px;font-size:28px}.topo dl{display:grid;grid-template-columns:max-content 1fr;gap:2px 12px;margin:12px 0 0}
.topo dt{color:var(--suave)}.topo dd{margin:0}
h3{font-size:16px;text-transform:uppercase;letter-spacing:.04em;margin:28px 0 12px}
.cartoes{display:grid;gap:12px}
.cartao{background:#fff;border:1px solid var(--borda);border-left:5px solid var(--cor);border-radius:10px;padding:12px 16px}
.cartao b{display:block}.cartao .nivel{font-size:12px;font-weight:700;color:var(--cor);text-transform:uppercase}
.cartao .sug{color:var(--suave);margin-top:4px}.cartao .sug:before{content:"→ ";color:var(--laranja)}
.oks{columns:2;column-gap:24px;background:#fff;border:1px solid var(--borda);border-radius:10px;padding:12px 16px;margin:0}
.oks li{break-inside:avoid;list-style:none}.oks li:before{content:"✓ ";color:#1f883d;font-weight:700}
pre{background:#fff;border:1px solid var(--borda);border-radius:10px;padding:16px;overflow-x:auto;font-size:12.5px;
font-family:Consolas,Menlo,monospace;white-space:pre-wrap}
pre .titulo{color:var(--laranja);font-weight:700}pre .ok{color:#1f883d;font-weight:700}
pre .atencao{color:#b7791f;font-weight:700}pre .falha{color:#cf222e;font-weight:700}pre .suave{color:var(--suave)}
footer{color:var(--suave);font-size:12px;margin-top:28px;border-top:1px solid var(--borda);padding-top:12px}
@media (max-width:640px){.topo{grid-template-columns:1fr}.oks{columns:1}}
@media print{body{background:#fff}.pagina{padding:0}.cartao,pre,.topo,.oks{break-inside:avoid}}
"""


def gerar_html(dados, agora=None):
    agora = agora or datetime.now()
    achados = analise.analisar(dados)
    nota = analise.resumo_nota(achados)
    cor = CORES[nota["nivel"]]
    s, c, m = dados["sistema"], dados["cpu"], dados["memoria"]
    host, maquina = _computador(dados)
    e = html.escape

    info = [("Computador", host), ("Equipamento", maquina), ("Sistema", f"{s['so']} {s['versao_so']} ({s['arquitetura']})"),
            ("Processador", c["modelo"]), ("Memória", f"{m['ram_total_gb']} GB"), ("Ligado há", f"{s['uptime_horas']} h")]
    dl = "".join(f"<dt>{e(k)}</dt><dd>{e(str(v))}</dd>" for k, v in info if v)

    problemas = [a for a in achados if a["nivel"] != "ok"]
    if problemas:
        cartoes = "".join(
            f'<div class="cartao" style="--cor:{CORES[a["nivel"]]}"><span class="nivel">{ROTULO[a["nivel"]]}</span>'
            f'<b>{e(a["titulo"])}</b>{e(a["detalhe"])}'
            + (f'<div class="sug">{e(a["sugestao"])}</div>' if a["sugestao"] else "") + "</div>"
            for a in problemas)
    else:
        cartoes = f'<div class="cartao" style="--cor:{CORES["ok"]}"><b>Nenhum problema encontrado.</b></div>'
    oks = "".join(f"<li><b>{e(a['titulo'])}:</b> {e(a['detalhe'])}</li>" for a in achados if a["nivel"] == "ok")
    detalhes = _linhas_para_html(apresentacao.linhas_detalhes(dados))

    return f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Diagnóstico – {e(host)} – {agora:%d/%m/%Y}</title><style>{CSS}</style></head>
<body><div class="pagina">
<header><h1><span>Diagnóstico</span> do computador</h1><p>{agora:%d/%m/%Y às %H:%M}</p></header>
<section class="topo">{_anel_svg(nota["pontuacao"], cor)}
<div><h2 style="color:{cor}">{e(nota["titulo"])}</h2><div>{e(apresentacao.descrever_nota(nota))}</div><dl>{dl}</dl></div></section>
<h3>O que está pesando</h3><div class="cartoes">{cartoes}</div>
{f'<h3>Em ordem</h3><ul class="oks">{oks}</ul>' if oks else ''}
<h3>Detalhes técnicos</h3><pre>{detalhes}</pre>
<footer>Gerado pelo Diagnóstico v{__version__}. Este relatório contém o nome do computador e o número de série:
revise antes de compartilhar com terceiros.</footer>
</div></body></html>
"""
