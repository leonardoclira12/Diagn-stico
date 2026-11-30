"""Ações com confirmação: inicialização, encerrar processo e regras de proteção."""
import struct
import subprocess
import sys
import time

import psutil

from diagnostico import acoes, analise
from diagnostico.analise import ATENCAO, OK
from diagnostico.coletores import inicializacao


def test_formato_do_registro_igual_ao_gerenciador_de_tarefas():
    ativo = acoes.valor_aprovacao(True)
    desativado = acoes.valor_aprovacao(False)
    assert ativo == bytes([2] + [0] * 11)
    assert len(desativado) == 12 and desativado[0] == 3
    filetime = struct.unpack("<Q", desativado[4:])[0]
    assert abs(filetime / 1e7 - 11644473600 - time.time()) < 5  # data/hora de agora no formato do Windows


def test_leitura_ativo_desativado():
    assert inicializacao.ativo_pelo_registro(None) is True
    assert inicializacao.ativo_pelo_registro(bytes([2] + [0] * 11)) is True
    assert inicializacao.ativo_pelo_registro(bytes([6] + [0] * 11)) is True
    assert inicializacao.ativo_pelo_registro(bytes([3] + [0] * 11)) is False
    assert inicializacao.ativo_pelo_registro(bytes([1] + [0] * 11)) is False


def test_desativados_nao_contam_na_regra():
    itens = [{"nome": f"p{i}", "ativo": i < 9} for i in range(15)]  # 9 ativos, 6 desativados
    achado = analise.analisar_inicializacao(itens)
    assert achado["nivel"] == OK
    assert "6 desativado(s)" in achado["detalhe"]
    assert analise.analisar_inicializacao([{"nome": "x"}] * 10)["nivel"] == ATENCAO  # sem "ativo" = ativo


def test_processos_essenciais_sao_protegidos():
    for nome in ("explorer.exe", "csrss.exe", "svchost.exe", "MemCompression", "WindowServer", "kernel_task"):
        assert acoes.processo_protegido(nome, 1234)
    assert acoes.processo_protegido("qualquer", 4)
    assert not acoes.processo_protegido("chrome.exe", 1234)
    ok, msg = acoes.encerrar_processo(1234, "lsass.exe")
    assert not ok and "essencial" in msg


def test_encerrar_processo_de_verdade():
    filho = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        nome = psutil.Process(filho.pid).name()
        ok, msg = acoes.encerrar_processo(filho.pid, nome)
        assert ok, msg
        assert filho.wait(timeout=10) is not None
    finally:
        if filho.poll() is None:
            filho.kill()


def test_nao_encerra_se_o_nome_mudou():
    filho = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
    try:
        ok, msg = acoes.encerrar_processo(filho.pid, "outro-programa.exe")
        assert not ok
        assert filho.poll() is None  # continua rodando
    finally:
        filho.kill()
