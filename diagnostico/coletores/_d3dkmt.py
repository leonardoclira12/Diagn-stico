"""Temperatura das placas de vídeo no Windows pela mesma interface que o Gerenciador de Tarefas usa
(D3DKMT, gdi32.dll). Não precisa de administrador nem de driver de terceiros.

Só aparece quando o driver da placa informa a temperatura (WDDM 2.4+, normalmente placas dedicadas).
Valores em décimos de grau Celsius.
"""
import ctypes
from ctypes import wintypes

KMTQAITYPE_ADAPTERREGISTRYINFO = 8
KMTQAITYPE_ADAPTERPERFDATA = 62
KMTQAITYPE_ADAPTERPERFDATA_CAPS = 63
MAX_ADAPTADORES = 16


class _LUID(ctypes.Structure):
    _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]


class _AdapterInfo(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint), ("AdapterLuid", _LUID), ("NumOfSources", ctypes.c_ulong),
                ("bPrecisePresentRegionsPreferred", wintypes.BOOL)]


class _EnumAdapters2(ctypes.Structure):
    _fields_ = [("NumAdapters", ctypes.c_ulong), ("pAdapters", ctypes.POINTER(_AdapterInfo))]


class _QueryAdapterInfo(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint), ("Type", ctypes.c_int), ("pPrivateDriverData", ctypes.c_void_p),
                ("PrivateDriverDataSize", ctypes.c_uint)]


class _CloseAdapter(ctypes.Structure):
    _fields_ = [("hAdapter", ctypes.c_uint)]


class _RegistryInfo(ctypes.Structure):
    _fields_ = [("AdapterString", ctypes.c_wchar * 260), ("BiosString", ctypes.c_wchar * 260),
                ("DacType", ctypes.c_wchar * 260), ("ChipType", ctypes.c_wchar * 260)]


class _PerfData(ctypes.Structure):
    _fields_ = [("PhysicalAdapterIndex", ctypes.c_uint32), ("MemoryFrequency", ctypes.c_ulonglong),
                ("MaxMemoryFrequency", ctypes.c_ulonglong), ("MaxMemoryFrequencyOC", ctypes.c_ulonglong),
                ("MemoryBandwidth", ctypes.c_ulonglong), ("PCIEBandwidth", ctypes.c_ulonglong),
                ("FanRPM", ctypes.c_ulong), ("Power", ctypes.c_ulong), ("Temperature", ctypes.c_ulong),
                ("PowerStateOverride", ctypes.c_ubyte)]


class _PerfCaps(ctypes.Structure):
    _fields_ = [("PhysicalAdapterIndex", ctypes.c_uint32), ("MaxMemoryBandwidth", ctypes.c_ulonglong),
                ("MaxPCIEBandwidth", ctypes.c_ulonglong), ("MaxFanRPM", ctypes.c_ulong),
                ("TemperatureMax", ctypes.c_ulong), ("TemperatureWarning", ctypes.c_ulong)]


def _consultar(gdi, h, tipo, estrutura):
    q = _QueryAdapterInfo(h, tipo, ctypes.cast(ctypes.pointer(estrutura), ctypes.c_void_p), ctypes.sizeof(estrutura))
    return gdi.D3DKMTQueryAdapterInfo(ctypes.byref(q)) == 0


def ler_gpus():
    """[{"nome", "temp_c", "temp_alerta_c", "temp_max_c", "ventoinha_rpm"}] das placas que informam temperatura."""
    gdi = ctypes.WinDLL("gdi32")
    lista = (_AdapterInfo * MAX_ADAPTADORES)()
    enum = _EnumAdapters2(MAX_ADAPTADORES, lista)
    if gdi.D3DKMTEnumAdapters2(ctypes.byref(enum)) != 0:
        return []
    gpus, vistos = [], set()
    for i in range(min(enum.NumAdapters, MAX_ADAPTADORES)):
        h = lista[i].hAdapter
        try:
            reg, perf, caps = _RegistryInfo(), _PerfData(), _PerfCaps()
            nome = reg.AdapterString.strip() if _consultar(gdi, h, KMTQAITYPE_ADAPTERREGISTRYINFO, reg) else ""
            if not nome or "basic render" in nome.lower() or not _consultar(gdi, h, KMTQAITYPE_ADAPTERPERFDATA, perf):
                continue
            if not perf.Temperature or nome in vistos:
                continue
            vistos.add(nome)
            tem_caps = _consultar(gdi, h, KMTQAITYPE_ADAPTERPERFDATA_CAPS, caps)
            gpus.append({
                "nome": nome,
                "temp_c": round(perf.Temperature / 10, 1),
                "temp_alerta_c": round(caps.TemperatureWarning / 10, 1) if tem_caps and caps.TemperatureWarning else None,
                "temp_max_c": round(caps.TemperatureMax / 10, 1) if tem_caps and caps.TemperatureMax else None,
                "ventoinha_rpm": perf.FanRPM or None,
            })
        finally:
            gdi.D3DKMTCloseAdapter(ctypes.byref(_CloseAdapter(h)))
    return gpus
