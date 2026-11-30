"""Temperaturas e redução de velocidade por calor (thermal throttling), sem drivers de terceiros.

Windows:
  - zonas térmicas ACPI (contador "Thermal Zone Information" do sistema): temperatura da região da
    placa/processador e quanto o processador está limitado pelo calor (PercentPassiveLimit < 100%);
  - placas de vídeo: mesma interface do Gerenciador de Tarefas (D3DKMT) e, se houver, nvidia-smi.
  Muitos notebooks informam um valor fixo de 27,85 °C na zona térmica: ele é marcado como "fixo" e ignorado.
Mac: pmset -g therm (limite de velocidade do processador por calor). Os Macs com Apple Silicon não expõem
  as temperaturas sem permissão de administrador.
Linux (testes): psutil.sensors_temperatures().

Retorno: {"zonas": [{"nome", "temp_c", "fixo"}], "limite_velocidade_pct", "gpus": [...]} ou None.
"""
import os
import platform
import re
import shutil

from . import _exec

SO = platform.system()
# 301 K (27,85 °C, "3010" em décimos de kelvin): valor "de mentira" que muitos firmwares devolvem

SCRIPT_WINDOWS = r"""
$z=@(Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation | ForEach-Object { @{nome=[string]$_.Name; dk=[int]$_.HighPrecisionTemperature; k=[int]$_.Temperature; limite=[int]$_.PercentPassiveLimit} })
@{lido=$true; zonas=$z} | ConvertTo-Json -Compress -Depth 4
"""


def kelvin_para_c(decimos_kelvin=None, kelvin=None):
    if decimos_kelvin:
        return round(decimos_kelvin / 10 - 273.15, 1)
    if kelvin:
        return round(kelvin - 273.15, 1)
    return None


def interpretar_windows(d):
    if not isinstance(d, dict) or not d.get("lido"):
        return None
    zonas, limites = [], []
    for z in _exec.lista(d.get("zonas")):
        c = kelvin_para_c(z.get("dk"), z.get("k"))
        if c is None or c <= 0 or c > 150:
            continue
        nome = (z.get("nome") or "Zona").replace("\\_TZ.", "")
        fixo = z.get("dk") == 3010 or (not z.get("dk") and z.get("k") == 301)
        zonas.append({"nome": nome, "temp_c": c, "fixo": fixo})
        if z.get("limite"):
            limites.append(int(z["limite"]))
    return {"zonas": zonas, "limite_velocidade_pct": min(limites) if limites else None, "gpus": []}


def interpretar_nvidia_smi(texto):
    gpus = []
    for linha in (texto or "").splitlines():
        partes = [p.strip() for p in linha.split(",")]
        if len(partes) >= 2 and re.fullmatch(r"\d+(\.\d+)?", partes[1]):
            gpus.append({"nome": partes[0], "temp_c": float(partes[1]), "temp_alerta_c": None, "temp_max_c": None,
                         "ventoinha_rpm": None})
    return gpus


def interpretar_pmset_therm(texto):
    """Mac: 'CPU_Speed_Limit = 80' → o processador está a 80% da velocidade por causa do calor."""
    m = re.search(r"CPU_Speed_Limit\s*=\s*(\d+)", texto or "")
    return {"zonas": [], "limite_velocidade_pct": int(m.group(1)) if m else None, "gpus": []}


def _gpus_windows():
    gpus = []
    try:
        from . import _d3dkmt
        gpus = _d3dkmt.ler_gpus()
    except (OSError, AttributeError, ValueError):
        gpus = []
    smi = shutil.which("nvidia-smi") or os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "System32", "nvidia-smi.exe")
    if os.path.exists(smi):
        vistos = {g["nome"] for g in gpus}
        saida = _exec.executar([smi, "--query-gpu=name,temperature.gpu", "--format=csv,noheader,nounits"], 10)
        gpus += [g for g in interpretar_nvidia_smi(saida) if g["nome"] not in vistos]
    return gpus


def _linux():
    try:
        import psutil
        sensores = psutil.sensors_temperatures() or {}
    except (AttributeError, OSError):
        return None
    zonas = [{"nome": f"{chip} {s.label}".strip(), "temp_c": round(s.current, 1), "fixo": False}
             for chip, lista in sensores.items() for s in lista if s.current]
    return {"zonas": zonas, "limite_velocidade_pct": None, "gpus": []}


def coletar():
    if SO == "Windows":
        info = interpretar_windows(_exec.json_ps(SCRIPT_WINDOWS, timeout=20)) or {"zonas": [], "limite_velocidade_pct": None}
        info["gpus"] = _gpus_windows()
        return info
    if SO == "Darwin":
        return interpretar_pmset_therm(_exec.executar(["pmset", "-g", "therm"], 10))
    return _linux()
