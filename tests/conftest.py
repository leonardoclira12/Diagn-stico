"""Dados de exemplo usados pelos testes (um computador fictício saudável)."""
import copy
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BASE = {
    "sistema": {"host": "PC-TESTE", "so": "Windows", "versao_so": "11", "build": "26100",
                "arquitetura": "AMD64", "uptime_horas": 5.0},
    "cpu": {"modelo": "CPU de teste", "nucleos_fisicos": 4, "nucleos_logicos": 8, "uso_percent": 20.0,
            "freq_atual_mhz": 2400, "freq_max_mhz": 3400},
    "memoria": {"ram_total_gb": 16.0, "ram_usada_gb": 6.0, "ram_livre_gb": 10.0, "ram_uso_percent": 40.0,
                "swap_total_gb": 2.0, "swap_uso_percent": 5.0},
    "disco": [{"ponto": "C:\\", "fs": "NTFS", "total_gb": 476.0, "livre_gb": 200.0, "uso_percent": 58.0}],
    "processos": {"por_cpu": [{"pid": 10, "nome": "app.exe", "cpu_percent": 5.0, "ram_percent": 2.0}],
                  "por_ram": [{"pid": 10, "nome": "app.exe", "cpu_percent": 5.0, "ram_percent": 2.0}]},
    "discos_fisicos": [{"nome": "NVMe Teste", "tipo": "SSD", "saude": "Saudável", "tamanho_gb": 512}],
    "inicializacao": [{"nome": "OneDrive", "comando": "onedrive.exe", "origem": "Registro (usuário)"}],
    "bateria": {"presente": False},
}


@pytest.fixture
def dados():
    """Cópia nova dos dados de exemplo para cada teste poder alterar à vontade."""
    return copy.deepcopy(BASE)
