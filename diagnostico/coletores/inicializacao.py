"""Programas que iniciam junto com o sistema.

Windows: chaves Run do Registro + pastas Inicializar.
Mac: LaunchAgents/LaunchDaemons + Itens de Login.
Linux (usado só para testes): ~/.config/autostart.
Cada item: {"nome", "comando", "origem", "ativo"} (+ "aprovacao" no Windows, usado para desativar).
"""
import glob
import os
import platform
import plistlib
import subprocess

SO = platform.system()


APROVADO = r"Software\Microsoft\Windows\CurrentVersion\Explorer\StartupApproved"


def ativo_pelo_registro(dados_binarios):
    """O Windows guarda em StartupApproved se cada item está ativo: 1º byte par = ativo, ímpar = desativado.
    Sem registro (None), o item está ativo."""
    if not dados_binarios:
        return True
    return dados_binarios[0] % 2 == 0


def _ler_aprovacao(winreg, raiz, sub):
    try:
        with winreg.OpenKey(raiz, APROVADO + "\\" + sub) as k:
            valores, i = {}, 0
            while True:
                try:
                    nome, dado, _ = winreg.EnumValue(k, i)
                except OSError:
                    return valores
                valores[nome] = dado
                i += 1
    except OSError:
        return {}


def _windows():
    import winreg

    itens = []
    chaves = [
        (winreg.HKEY_CURRENT_USER, "HKCU", r"Software\Microsoft\Windows\CurrentVersion\Run", "Registro (usuário)", 0, "Run"),
        (winreg.HKEY_LOCAL_MACHINE, "HKLM", r"Software\Microsoft\Windows\CurrentVersion\Run", "Registro (todos)", winreg.KEY_WOW64_64KEY, "Run"),
        (winreg.HKEY_LOCAL_MACHINE, "HKLM", r"Software\Microsoft\Windows\CurrentVersion\Run", "Registro (todos, 32 bits)", winreg.KEY_WOW64_32KEY, "Run32"),
    ]
    vistos = set()
    for raiz, nome_raiz, caminho, origem, flag, sub in chaves:
        aprov = _ler_aprovacao(winreg, raiz, sub)
        try:
            with winreg.OpenKey(raiz, caminho, 0, winreg.KEY_READ | flag) as k:
                i = 0
                while True:
                    try:
                        nome, valor, _ = winreg.EnumValue(k, i)
                    except OSError:
                        break
                    i += 1
                    if (nome_raiz, nome, str(valor)) in vistos:
                        continue  # mesma chave vista pelas duas visões (32/64 bits)
                    vistos.add((nome_raiz, nome, str(valor)))
                    itens.append({"nome": nome, "comando": str(valor), "origem": origem,
                                  "ativo": ativo_pelo_registro(aprov.get(nome)),
                                  "aprovacao": {"raiz": nome_raiz, "sub": sub, "valor": nome}})
        except OSError:
            continue

    pastas = [
        (os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup"), "Pasta Inicializar (usuário)",
         winreg.HKEY_CURRENT_USER, "HKCU"),
        (os.path.expandvars(r"%PROGRAMDATA%\Microsoft\Windows\Start Menu\Programs\StartUp"), "Pasta Inicializar (todos)",
         winreg.HKEY_LOCAL_MACHINE, "HKLM"),
    ]
    for pasta, origem, raiz, nome_raiz in pastas:
        aprov = _ler_aprovacao(winreg, raiz, "StartupFolder")
        for arq in glob.glob(os.path.join(pasta, "*")):
            arquivo = os.path.basename(arq)
            if arquivo.lower() == "desktop.ini":
                continue
            itens.append({"nome": os.path.splitext(arquivo)[0], "comando": arq, "origem": origem,
                          "ativo": ativo_pelo_registro(aprov.get(arquivo)),
                          "aprovacao": {"raiz": nome_raiz, "sub": "StartupFolder", "valor": arquivo}})
    return itens


def _mac():
    itens = []
    pastas = [
        (os.path.expanduser("~/Library/LaunchAgents"), "LaunchAgent (usuário)"),
        ("/Library/LaunchAgents", "LaunchAgent (todos)"),
        ("/Library/LaunchDaemons", "LaunchDaemon (sistema)"),
    ]
    for pasta, origem in pastas:
        for arq in glob.glob(os.path.join(pasta, "*.plist")):
            try:
                with open(arq, "rb") as f:
                    info = plistlib.load(f)
            except Exception:
                continue
            if info.get("Disabled") is True:
                continue
            cmd = " ".join(info.get("ProgramArguments") or [info.get("Program", "")]).strip()
            itens.append({"nome": info.get("Label", os.path.basename(arq)), "comando": cmd, "origem": origem})

    try:  # Itens de Login (pode pedir permissão de Automação na primeira vez)
        r = subprocess.run(
            ["osascript", "-e", 'tell application "System Events" to get the name of every login item'],
            capture_output=True, text=True, timeout=5)
        if r.returncode == 0:
            for nome in [n.strip() for n in r.stdout.split(",") if n.strip()]:
                itens.append({"nome": nome, "comando": "", "origem": "Item de Login"})
    except Exception:
        pass
    return itens


def _linux():
    itens = []
    for arq in glob.glob(os.path.expanduser("~/.config/autostart/*.desktop")):
        nome, cmd = os.path.basename(arq), ""
        try:
            with open(arq, encoding="utf-8", errors="ignore") as f:
                for linha in f:
                    if linha.startswith("Name=") and nome == os.path.basename(arq):
                        nome = linha.split("=", 1)[1].strip()
                    elif linha.startswith("Exec="):
                        cmd = linha.split("=", 1)[1].strip()
        except OSError:
            continue
        itens.append({"nome": nome, "comando": cmd, "origem": "Autostart"})
    return itens


def coletar():
    try:
        if SO == "Windows":
            return _windows()
        if SO == "Darwin":
            return _mac()
        return _linux()
    except Exception:
        return []
