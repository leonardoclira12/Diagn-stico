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
import threading

from . import _exec

SO = platform.system()
# 301 K (27,85 °C, "3010" em décimos de kelvin): valor "de mentira" que muitos firmwares devolvem

SCRIPT_WINDOWS = r"""
$z=@(Get-CimInstance Win32_PerfFormattedData_Counters_ThermalZoneInformation | ForEach-Object { @{nome=[string]$_.Name; dk=[int]$_.HighPrecisionTemperature; k=[int]$_.Temperature; limite=[int]$_.PercentPassiveLimit} })
$p=Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation -Filter "Name='_Total'"
@{lido=$true; zonas=$z; freio=@{limite=[int]$p.PercentPerformanceLimit; motivos=[int]$p.PerformanceLimitFlags; desempenho=[int]$p.PercentProcessorPerformance}} | ConvertTo-Json -Compress -Depth 4
"""

# Por que o processador está freado ("Performance Limit Flags" do Windows, mesmos bits do PEP_PPM_PERF_CONSTRAINTS):
# o próprio processador informa ao Windows, então funciona sem driver e mesmo com a zona térmica ACPI parada.
MOTIVOS_FREIO = {0x1: "calor", 0x2: "energia", 0x4: "dependencia"}

# Leitura contínua do freio durante o Monitoramento (uma linha "limite;motivos" por segundo)
SCRIPT_FREIO_CONTINUO = r"""
while($true){ $p=Get-CimInstance Win32_PerfFormattedData_Counters_ProcessorInformation -Filter "Name='_Total'"
  [Console]::Out.WriteLine(([string]$p.PercentPerformanceLimit)+';'+([string]$p.PerformanceLimitFlags)); [Console]::Out.Flush(); Start-Sleep -Milliseconds 900 }
"""


def motivos_freio(bits):
    return [nome for bit, nome in MOTIVOS_FREIO.items() if int(bits or 0) & bit]


def interpretar_freio(f):
    """{"limite_pct", "motivos": ["calor", ...]} a partir dos contadores do processador."""
    if not isinstance(f, dict) or not f.get("limite"):
        return None
    return {"limite_pct": int(f["limite"]), "motivos": motivos_freio(f.get("motivos"))}


def resumir_amostras_freio(amostras):
    """Amostras (limite_pct, bits) colhidas no Monitoramento → quanto do tempo o processador ficou freado por calor."""
    if not amostras:
        return None
    n = len(amostras)
    calor = [lim for lim, bits in amostras if int(bits) & 0x1]
    return {
        "amostras": n,
        "calor_tempo_pct": round(100 * len(calor) / n),
        "calor_limite_min": min(calor) if calor else None,
        "energia_tempo_pct": round(100 * sum(1 for _, bits in amostras if int(bits) & 0x2) / n),
        "limite_min": min(lim for lim, _ in amostras),
    }


class AmostradorFreio:
    """Acompanha o freio do processador enquanto o Monitoramento roda (Windows: contadores; Mac: pmset)."""

    def __init__(self):
        self.amostras, self._proc, self._parar = [], None, threading.Event()
        self._thread = None

    def iniciar(self):
        if SO == "Windows":
            self._proc = _exec.processo_powershell(SCRIPT_FREIO_CONTINUO)
            if self._proc:
                self._thread = threading.Thread(target=self._ler_windows, daemon=True)
        elif SO == "Darwin":
            self._thread = threading.Thread(target=self._ler_mac, daemon=True)
        if self._thread:
            self._thread.start()
        return self

    def _ler_windows(self):
        for linha in self._proc.stdout:
            partes = linha.strip().split(";")
            if len(partes) == 2 and all(p.isdigit() for p in partes) and int(partes[0]) > 0:
                self.amostras.append((int(partes[0]), int(partes[1])))

    def _ler_mac(self):
        while not self._parar.wait(3):
            limite = interpretar_pmset_therm(_exec.executar(["pmset", "-g", "therm"], 5))["limite_velocidade_pct"]
            if limite is not None:
                self.amostras.append((limite, 0x1 if limite < 100 else 0))

    def parar(self):
        self._parar.set()
        if self._proc:
            try:
                self._proc.kill()
            except OSError:
                pass
        if self._thread:
            self._thread.join(timeout=3)
        return resumir_amostras_freio(list(self.amostras))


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
    return {"zonas": zonas, "limite_velocidade_pct": min(limites) if limites else None, "gpus": [],
            "freio": interpretar_freio(d.get("freio"))}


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
    limite = int(m.group(1)) if m else None
    freio = {"limite_pct": limite, "motivos": ["calor"] if limite < 100 else []} if limite is not None else None
    return {"zonas": [], "limite_velocidade_pct": None, "gpus": [], "freio": freio}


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
    return {"zonas": zonas, "limite_velocidade_pct": None, "gpus": [], "freio": None}


def coletar():
    if SO == "Windows":
        info = (interpretar_windows(_exec.json_ps(SCRIPT_WINDOWS, timeout=20))
                or {"zonas": [], "limite_velocidade_pct": None, "freio": None})
        info["gpus"] = _gpus_windows()
        return info
    if SO == "Darwin":
        return interpretar_pmset_therm(_exec.executar(["pmset", "-g", "therm"], 10))
    return _linux()
