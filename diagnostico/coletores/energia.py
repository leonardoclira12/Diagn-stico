"""Desligamentos inesperados dos últimos 30 dias, com a causa provável de cada um.

Windows: eventos Kernel-Power 41 (o sistema religou sem ter desligado direito). Os detalhes do evento
dizem o que aconteceu antes da queda:
  - BugcheckCode diferente de 0 ............ tela azul;
  - botão de energia pressionado/segurado ... travou e alguém desligou no botão;
  - SleepInProgress diferente de 0 ......... caiu ao suspender ou ao voltar da suspensão;
  - tudo zerado ............................. perdeu energia de uma vez (tomada, carregador, bateria,
                                              placa ou superaquecimento).
Mac: "Previous shutdown cause" no registro do sistema (códigos documentados pela comunidade Apple).

Retorno: {"dias", "quedas": [{"quando", "tipo", "codigo"}], "contagem": {tipo: n}, "desligamentos_normais"}
"""
import platform
import re

from . import _exec

SO = platform.system()
DIAS = 30
TIPOS = ("energia", "botao", "tela_azul", "suspensao", "temperatura", "travamento", "outro")
NOMES = {
    "energia": "Perda de energia",
    "botao": "Desligado no botão (travou antes)",
    "tela_azul": "Tela azul",
    "suspensao": "Falha ao suspender ou voltar",
    "temperatura": "Superaquecimento",
    "travamento": "Sistema parou de responder",
    "outro": "Causa não identificada",
}

SCRIPT_WINDOWS = r"""
$d=(Get-Date).AddDays(-30)
$ev=@(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='Microsoft-Windows-Kernel-Power';Id=41;StartTime=$d})
$q=@(foreach($e in $ev){ $m=@{}; foreach($n in ([xml]$e.ToXml()).Event.EventData.Data){ $m[[string]$n.Name]=[string]$n.'#text' }
  @{quando=$e.TimeCreated.ToString('yyyy-MM-dd HH:mm'); bugcheck=$m['BugcheckCode']; botao=$m['PowerButtonTimestamp']; longo=$m['LongPowerButtonPressDetected']; suspensao=$m['SleepInProgress']} })
$u=@(Get-WinEvent -FilterHashtable @{LogName='System';ProviderName='User32';Id=1074;StartTime=$d}).Count
@{lido=$true; quedas=$q; normais=$u} | ConvertTo-Json -Compress -Depth 4
"""

# Mac: causas de desligamento (valores negativos são falhas detectadas pelo hardware).
_MAC_CAUSAS = {0: "energia", 3: "botao", -60: "outro", -61: "travamento", -62: "travamento", -112: "travamento",
               -3: "temperatura", -71: "temperatura", -74: "temperatura", -86: "temperatura", -95: "temperatura",
               -100: "temperatura", -75: "energia", -78: "energia", -79: "energia", -101: "energia",
               -102: "energia", -103: "energia", -104: "energia"}
_MAC_NORMAL = (5,)
_RE_MAC = re.compile(r"^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}).*Previous shutdown cause:\s*(-?\d+)")


def _numero(valor):
    try:
        return int(str(valor).strip() or 0)
    except ValueError:
        return 0


def classificar_windows(q):
    """Tipo provável de uma queda a partir dos dados do evento Kernel-Power 41."""
    if _numero(q.get("bugcheck")):
        return "tela_azul"
    if str(q.get("longo", "")).lower() == "true" or _numero(q.get("botao")):
        return "botao"
    if _numero(q.get("suspensao")):
        return "suspensao"
    return "energia"


def _resumo(quedas, normais=None):
    contagem = {t: 0 for t in TIPOS}
    for q in quedas:
        contagem[q["tipo"]] += 1
    quedas = sorted(quedas, key=lambda q: q["quando"], reverse=True)
    return {"dias": DIAS, "quedas": quedas, "contagem": contagem, "desligamentos_normais": normais}


def interpretar_windows(d):
    if not isinstance(d, dict) or not d.get("lido"):
        return None
    quedas = []
    for q in _exec.lista(d.get("quedas")):
        tipo = classificar_windows(q)
        codigo = _numero(q.get("bugcheck"))
        quedas.append({"quando": q.get("quando"), "tipo": tipo,
                       "codigo": f"0x{codigo:X}" if tipo == "tela_azul" else None})
    return _resumo(quedas, d.get("normais"))


def interpretar_mac(texto):
    quedas, normais = [], 0
    for linha in (texto or "").splitlines():
        m = _RE_MAC.search(linha.strip())
        if not m:
            continue
        codigo = int(m.group(2))
        if codigo in _MAC_NORMAL:
            normais += 1
            continue
        quedas.append({"quando": m.group(1), "tipo": _MAC_CAUSAS.get(codigo, "outro"), "codigo": str(codigo)})
    return _resumo(quedas, normais)


def coletar():
    if SO == "Windows":
        return interpretar_windows(_exec.json_ps(SCRIPT_WINDOWS, timeout=40))
    if SO == "Darwin":
        saida = _exec.executar(["log", "show", "--style", "compact", "--last", f"{DIAS}d", "--predicate",
                                'eventMessage CONTAINS "Previous shutdown cause"'], timeout=90)
        return interpretar_mac(saida) if saida else None
    return None
