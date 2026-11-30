"""Ações que mudam o sistema. A interface só chama estas funções depois de o usuário confirmar.

- Programas da inicialização (Windows): desativa/reativa do mesmo jeito que o Gerenciador de Tarefas
  (chave StartupApproved). Nada é apagado: dá para reativar a qualquer momento, aqui ou no Gerenciador.
- Encerrar processo: recusa processos essenciais do sistema e confere o nome antes de encerrar.
- Cache de DNS: Windows "ipconfig /flushdns"; Mac pede a senha de administrador do próprio macOS.

Cada função devolve (ok: bool, mensagem: str).
"""
import platform
import struct
import subprocess
import time

import psutil

from .coletores import _exec

SO = platform.system()

# Processos que não podem ser encerrados pelo app (derrubariam o sistema ou a sessão).
PROTEGIDOS = {
    "system", "registry", "smss.exe", "csrss.exe", "wininit.exe", "winlogon.exe", "services.exe", "lsass.exe",
    "lsaiso.exe", "svchost.exe", "fontdrvhost.exe", "dwm.exe", "explorer.exe", "memory compression", "memcompression",
    "secure system", "msmpeng.exe", "sihost.exe", "ctfmon.exe", "spoolsv.exe", "audiodg.exe",
    "kernel_task", "launchd", "windowserver", "loginwindow", "finder", "dock", "systemuiserver", "kextd",
    "systemd", "init", "xorg", "gnome-shell",
}


def processo_protegido(nome, pid):
    return pid in (0, 4) or (nome or "").strip().lower() in PROTEGIDOS


def encerrar_processo(pid, nome):
    if processo_protegido(nome, pid):
        return False, f"{nome} é um processo essencial do sistema e não pode ser encerrado por aqui."
    try:
        p = psutil.Process(pid)
        if p.name() != nome:  # o programa já fechou e o número foi reaproveitado por outro
            return False, f"{nome} não está mais em execução."
        p.terminate()
        try:
            p.wait(timeout=5)
        except psutil.TimeoutExpired:
            p.kill()
        return True, f"{nome} foi encerrado."
    except psutil.NoSuchProcess:
        return False, f"{nome} não está mais em execução."
    except psutil.AccessDenied:
        return False, f"Sem permissão para encerrar {nome}. Tente reabrir o app como administrador."


def _filetime_agora():
    return int((time.time() + 11644473600) * 10_000_000)  # 100 ns desde 1601 (formato do Windows)


def valor_aprovacao(ativar):
    """12 bytes no formato do Gerenciador de Tarefas: 02 = ativo; 03 + data/hora = desativado."""
    if ativar:
        return bytes([2]) + bytes(11)
    return bytes([3, 0, 0, 0]) + struct.pack("<Q", _filetime_agora())


def alternar_inicializacao(item, ativar):
    if SO != "Windows":
        return False, "No Mac, use o botão de atalho para os Itens de início de sessão."
    aprov = item.get("aprovacao")
    if not aprov:
        return False, "Este item não pode ser alterado por aqui."
    import winreg
    raiz = winreg.HKEY_CURRENT_USER if aprov["raiz"] == "HKCU" else winreg.HKEY_LOCAL_MACHINE
    caminho = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved" + "\\" + aprov["sub"]
    try:
        with winreg.CreateKeyEx(raiz, caminho, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, aprov["valor"], 0, winreg.REG_BINARY, valor_aprovacao(ativar))
    except PermissionError:
        return False, (f"{item['nome']} vale para todos os usuários e só pode ser alterado com permissão de "
                       "administrador (Ferramentas → Reabrir como administrador).")
    except OSError as e:
        return False, f"Não foi possível alterar {item['nome']}: {e}"
    item["ativo"] = ativar
    acao = "vai abrir" if ativar else "não vai mais abrir"
    return True, f"{item['nome']} {acao} junto com o Windows (vale a partir do próximo início)."


def limpar_cache_dns():
    if SO == "Windows":
        saida = _exec.executar(["ipconfig", "/flushdns"], 20)
        ok = bool(saida.strip())
        return ok, ("Cache de DNS limpo." if ok else "O Windows não confirmou a limpeza do cache de DNS.")
    if SO == "Darwin":
        script = ('do shell script "dscacheutil -flushcache; killall -HUP mDNSResponder" '
                  "with administrator privileges")
        try:
            r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=120)
        except (OSError, subprocess.TimeoutExpired):
            return False, "Não foi possível limpar o cache de DNS."
        return (True, "Cache de DNS limpo.") if r.returncode == 0 else (False, "Limpeza cancelada.")
    return False, "Disponível no Windows e no Mac."
