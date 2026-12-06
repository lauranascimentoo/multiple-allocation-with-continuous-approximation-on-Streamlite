"""Caminhos de erro de solve_multiple_allocation_p_hub devolvem 4 valores
(modelo, hubs, rotas, x_values), como o retorno de sucesso, e o run_model marca
a execução como falha em vez de quebrar com 'not enough values to unpack'.
"""
import pytest

gp = pytest.importorskip("gurobipy")

import multiple_allocation  # noqa: E402
from conftest import INSTANCE_REL  # noqa: E402
from utils import run_model as rm  # noqa: E402


@pytest.fixture
def sem_log(monkeypatch, tmp_path):
    monkeypatch.setattr(multiple_allocation, "write_execution_log", lambda *a, **k: None)
    monkeypatch.setattr(rm, "OUTPUTS_DIR", tmp_path)


def _erro_init(*args, **kwargs):
    raise gp.GurobiError(10001, "erro simulado de inicializacao")


def test_run_model_nao_quebra_quando_gurobi_nao_inicia(monkeypatch, sem_log):
    """Linha 72: falha ao criar o modelo -> (None, [], {}, {})."""
    monkeypatch.setattr(multiple_allocation.gp, "Model", _erro_init)
    for modelo in ("multiple_ca", "multiple_normal"):
        r = rm.run_model(modelo, {"relative_path": INSTANCE_REL}, 11, 5, 0.5, 30)
        assert r["ok"] is False
        assert "unpack" not in r.get("error", "")
        assert "error" not in r  # não houve exceção: falha tratada
        assert r["selected_hubs"] == [] and r["x_values"] == {}


def _args_pequenos():
    nodes = [1, 2, 3]
    flow = {(i, j): 1.0 for i in nodes for j in nodes if i != j}
    zero = {(a, b): 1.0 for a in nodes for b in nodes}
    return dict(distance=zero, nodes=nodes, flow=flow, alpha=0.5, c_col=zero,
                c_ent=zero, c_hub=zero, p=2, instance_path="teste")


def _modelo_proxy(optimize):
    """Modelo real do Gurobi (sem resolver) com optimize substituído."""
    real_model = gp.Model

    class Proxy:
        SolCount = 0

        def __init__(self, *a, **k):
            self._m = real_model(*a, **k)

        def __getattr__(self, nome):
            return getattr(self._m, nome)

        def optimize(self):
            optimize()

    return Proxy


@pytest.mark.gurobi
def test_erro_na_otimizacao_devolve_4_valores(monkeypatch, sem_log):
    """Linha 161: GurobiError em optimize()."""
    def falha():
        raise gp.GurobiError(10001, "erro simulado")

    monkeypatch.setattr(multiple_allocation.gp, "Model", _modelo_proxy(falha))
    resultado = multiple_allocation.solve_multiple_allocation_p_hub(**_args_pequenos())
    assert len(resultado) == 4
    assert resultado[1:] == ([], {}, {})


@pytest.mark.gurobi
def test_sem_solucao_devolve_4_valores(monkeypatch, sem_log):
    """Linha 166: optimize() termina sem solução (SolCount == 0)."""
    monkeypatch.setattr(multiple_allocation.gp, "Model", _modelo_proxy(lambda: None))
    resultado = multiple_allocation.solve_multiple_allocation_p_hub(**_args_pequenos())
    assert len(resultado) == 4
    assert resultado[1:] == ([], {}, {})
