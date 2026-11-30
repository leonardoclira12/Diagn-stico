"""Histórico de diagnósticos, guardado só neste computador.

Cada diagnóstico vira um resumo pequeno (data, nota, uso de CPU/RAM/disco e os títulos dos problemas)
em um arquivo JSON na pasta de dados do usuário. Serve para ver a evolução da nota e comparar
"antes e depois" (por exemplo, antes e depois de uma limpeza).
"""
import json
import os
import platform
from datetime import datetime

LIMITE = 100  # diagnósticos guardados (os mais antigos saem)


def pasta_dados():
    so = platform.system()
    if so == "Windows":
        base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
        return os.path.join(base, "Diagnostico")
    if so == "Darwin":
        return os.path.expanduser("~/Library/Application Support/Diagnostico")
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "diagnostico")


def arquivo_padrao():
    return os.path.join(pasta_dados(), "historico.json")


def carregar(arquivo=None):
    try:
        with open(arquivo or arquivo_padrao(), encoding="utf-8") as f:
            dados = json.load(f)
        return dados if isinstance(dados, list) else []
    except (OSError, ValueError):
        return []


def criar_registro(dados, achados, nota, agora=None):
    agora = agora or datetime.now()
    disco = dados["disco"][0]["uso_percent"] if dados.get("disco") else None
    return {
        "data": agora.isoformat(timespec="seconds"),
        "host": dados["sistema"]["host"],
        "pontuacao": nota["pontuacao"],
        "nivel": nota["nivel"],
        "titulo": nota["titulo"],
        "falhas": nota["falhas"],
        "atencoes": nota["atencoes"],
        "cpu": dados["cpu"]["uso_percent"],
        "ram": dados["memoria"]["ram_uso_percent"],
        "disco": disco,
        "problemas": [a["titulo"] for a in achados if a["nivel"] != "ok"],
    }


def registrar(dados, achados, nota, arquivo=None, agora=None):
    """Acrescenta o diagnóstico ao histórico. Devolve o registro (ou None se não conseguiu gravar)."""
    arquivo = arquivo or arquivo_padrao()
    registro = criar_registro(dados, achados, nota, agora)
    lista = (carregar(arquivo) + [registro])[-LIMITE:]
    try:
        os.makedirs(os.path.dirname(arquivo), exist_ok=True)
        temporario = arquivo + ".tmp"
        with open(temporario, "w", encoding="utf-8") as f:
            json.dump(lista, f, ensure_ascii=False, indent=1)
        os.replace(temporario, arquivo)  # nunca deixa o arquivo pela metade
    except OSError:
        return None
    return registro


def do_computador(lista, host):
    return [r for r in lista if r.get("host") == host]


def comparar(anterior, atual):
    """O que mudou entre dois diagnósticos: diferença de nota, problemas resolvidos e novos."""
    if not anterior or not atual:
        return None
    antes, depois = set(anterior.get("problemas", [])), set(atual.get("problemas", []))
    return {
        "delta": atual["pontuacao"] - anterior["pontuacao"],
        "desde": anterior["data"],
        "resolvidos": sorted(antes - depois),
        "novos": sorted(depois - antes),
    }


def formatar_data(iso):
    try:
        return datetime.fromisoformat(iso).strftime("%d/%m %H:%M")
    except (TypeError, ValueError):
        return str(iso)


def linhas_historico(lista):
    """Texto da página Histórico: comparação com o anterior e a lista (mais recente primeiro)."""
    if not lista:
        return [("Nenhum diagnóstico salvo ainda. Cada vez que você executa o diagnóstico, o resultado "
                 "fica guardado aqui (só neste computador).\n", "suave")]
    out = []
    comp = comparar(lista[-2], lista[-1]) if len(lista) >= 2 else None
    if comp:
        sinal = f"+{comp['delta']}" if comp["delta"] > 0 else str(comp["delta"])
        tag = "ok" if comp["delta"] > 0 else "falha" if comp["delta"] < 0 else ""
        out.append((f"COMPARADO AO DIAGNÓSTICO DE {formatar_data(comp['desde'])}\n", "titulo"))
        out.append((f" Nota: {sinal} ponto(s)\n", tag))
        for t in comp["resolvidos"]:
            out.append((f" ✓ Resolvido: {t}\n", "ok"))
        for t in comp["novos"]:
            out.append((f" ● Novo: {t}\n", "atencao"))
        if not comp["resolvidos"] and not comp["novos"]:
            out.append((" Os mesmos problemas do diagnóstico anterior.\n", "suave"))
        out.append(("\n", ""))
    out.append(("DIAGNÓSTICOS ANTERIORES\n", "titulo"))
    for r in reversed(lista[-30:]):
        disco = f"  disco {r['disco']:.0f}%" if r.get("disco") is not None else ""
        out.append((f" {formatar_data(r['data'])}  ", ""))
        out.append((f"{r['titulo']:<9} {r['pontuacao']:>3}", r["nivel"]))
        out.append((f"   CPU {r['cpu']:.0f}%  RAM {r['ram']:.0f}%{disco}  ·  {len(r['problemas'])} problema(s)\n", "suave"))
    return out
