"""Informações e uso de CPU."""
import platform
import subprocess

import psutil

SO = platform.system()


def nome_processador():
    """Nome comercial do processador (ex.: "13th Gen Intel(R) Core(TM) i5-13420H").

    platform.processor() no Windows devolve só a família ("Intel64 Family 6 Model 186..."), então o nome
    vem do Registro (Windows), do sysctl (Mac) ou de /proc/cpuinfo (Linux)."""
    try:
        if SO == "Windows":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
                nome = winreg.QueryValueEx(k, "ProcessorNameString")[0]
        elif SO == "Darwin":
            nome = subprocess.run(["sysctl", "-n", "machdep.cpu.brand_string"], capture_output=True, text=True,
                                  timeout=5).stdout
        else:
            with open("/proc/cpuinfo", encoding="utf-8", errors="ignore") as f:
                nome = next((linha.split(":", 1)[1] for linha in f if linha.startswith("model name")), "")
        nome = " ".join(str(nome).split())
        if nome:
            return nome
    except (OSError, subprocess.SubprocessError, ImportError):
        pass
    return platform.processor() or platform.machine()


def coletar(amostra_seg=1.0):
    freq = psutil.cpu_freq()
    return {
        "modelo": nome_processador(),
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(logical=True),
        "uso_percent": psutil.cpu_percent(interval=amostra_seg),
        "freq_atual_mhz": round(freq.current) if freq else None,
        "freq_max_mhz": round(freq.max) if freq and freq.max else None,
    }
