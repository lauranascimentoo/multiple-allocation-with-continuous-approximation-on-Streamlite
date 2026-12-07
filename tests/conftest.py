"""Fixtures compartilhadas.

A leitura usa utilidades.load_sp_instance, a mesma função e os mesmos argumentos
(n_limit, override_p, alpha) que utils/run_model.run_model usa. Os caminhos são
resolvidos a partir da raiz do repositório, sem os.chdir global.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
os.environ.setdefault("SP_SKIP_PLOT_SHOW", "1")

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest  # noqa: E402

from utilidades import load_sp_instance  # noqa: E402
from configs.parametros import INSTANCIA_11, P_PADRAO  # noqa: E402

INSTANCE_REL = INSTANCIA_11
INSTANCE_PATH = ROOT / INSTANCE_REL


def _carregar(alpha, p=P_PADRAO):
    data = load_sp_instance(INSTANCE_PATH, n_limit=11, override_p=p, alpha=alpha)
    assert len(data["nodes"]) == 11
    assert len(data["flow"]) == 110
    return data


@pytest.fixture(scope="session")
def data_11():
    return _carregar(0.5)


@pytest.fixture(scope="session")
def data_11_factory():
    cache = {}

    def factory(alpha, p=5):
        key = (float(alpha), p)
        if key not in cache:
            cache[key] = _carregar(alpha, p)
        return cache[key]

    return factory
