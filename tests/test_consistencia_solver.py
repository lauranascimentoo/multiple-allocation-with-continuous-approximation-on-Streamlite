"""Teste 3: consistência com o Gurobi (MT e MAC, 11 nós, alpha=0,5, p=5).

ATENÇÃO: os valores de referência de test_valores_de_referencia (hubs, C_AC_SAC,
C_AC_ST, B_AC, I1, I2, I3) foram calculados em 06/12/2026 com os parâmetros AC
da instância daquela data (e Gurobi 13.0.3). Precisam ser REGENERADOS quando os
parâmetros AC mudarem (ex.: parametrização de Q, nova instância).
"""
import copy
from math import isclose

import pytest

pytestmark = pytest.mark.gurobi

gp = pytest.importorskip("gurobipy")

from conftest import INSTANCE_REL  # noqa: E402
from utils import run_model as rm  # noqa: E402
from utils.indicadores_de_comparacao import executar_comparacao  # noqa: E402

ALPHA, P = 0.5, 5


@pytest.fixture(scope="module")
def resolvido(tmp_path_factory):
    import multiple_allocation

    mp = pytest.MonkeyPatch()
    out = tmp_path_factory.mktemp("outputs")
    mp.setattr(rm, "OUTPUTS_DIR", out)  # PNGs vão para tmp
    mp.setattr(multiple_allocation, "write_execution_log", lambda *a, **k: None)  # sem log de execução
    try:
        res = {}
        for nome in ("multiple_normal", "multiple_ca"):
            res[nome] = rm.run_model(nome, {"relative_path": INSTANCE_REL}, 11, P, ALPHA, 300)
            if res[nome].get("error") and "icen" in res[nome]["error"]:
                pytest.skip(f"Gurobi indisponível: {res[nome]['error']}")
            assert res[nome]["ok"], res[nome].get("error")
        t, ac = res["multiple_normal"], res["multiple_ca"]
        ind = executar_comparacao(t, ac, alpha=ALPHA)
    finally:
        mp.undo()
    return t, ac, ind


def test_otimo_gap_zero(resolvido):
    t, ac, _ = resolvido
    for s in (t, ac):
        assert s["model_status"] == gp.GRB.OPTIMAL
        assert s["gap"] == pytest.approx(0.0, abs=1e-9)


def test_custo_igual_objetivo_e_ordem(resolvido):
    t, ac, ind = resolvido
    c_st = ind["indicador_5"]["tradicional"]["custo_total"]
    c_sac = ind["indicador_5"]["aproximacao_continua"]["custo_total"]
    b = 100.0 * (c_st - c_sac) / c_st
    assert isclose(c_sac, ac["objective"], rel_tol=1e-9, abs_tol=1e-4)
    assert c_sac <= c_st + 1e-6
    assert isclose(b, ind["indicador_6"]["beneficio_percentual"], rel_tol=1e-9)


def test_soma_x_um_por_par(resolvido):
    t, ac, _ = resolvido
    for s in (t, ac):
        soma = {}
        for (i, j, _k, _m), v in s["x_values"].items():
            soma[(i, j)] = soma.get((i, j), 0.0) + v
        assert set(soma) == set(s["flow"])
        assert all(abs(v - 1.0) <= 1e-6 for v in soma.values())


def test_mesmas_matrizes(resolvido):
    t, ac, _ = resolvido
    for campo in ("flow", "c_col", "c_ent", "c_hub_matrix"):
        assert t[campo] == ac[campo]


def test_valores_de_referencia(resolvido):
    t, ac, ind = resolvido
    c_st = ind["indicador_5"]["tradicional"]["custo_total"]
    c_sac = ind["indicador_5"]["aproximacao_continua"]["custo_total"]
    assert set(t["selected_hubs"]) == {1, 2, 3, 5, 8}
    assert set(ac["selected_hubs"]) == {1, 2, 8, 9, 11}
    assert isclose(c_sac, 239987.5485243802, rel_tol=1e-6)
    assert isclose(c_st, 244386.0082037, rel_tol=1e-6)
    assert isclose(100 * (c_st - c_sac) / c_st, 1.7998, rel_tol=1e-4)
    assert ind["indicador_1"]["hubs_comuns"] == 3
    assert isclose(ind["indicador_2"]["jaccard"], 0.4286, abs_tol=1e-4)
    assert isclose(ind["indicador_3"]["percentual_realocada"], 46.60, abs_tol=5e-3)
    assert ind["indicador_3"]["pares_alterados"] == 90


def test_c_col_diferente_levanta_value_error(resolvido):
    t, ac, _ = resolvido
    ac2 = copy.deepcopy(ac)
    chave = next(iter(ac2["c_col"]))
    ac2["c_col"][chave] += 1.0
    with pytest.raises(ValueError):
        executar_comparacao(t, ac2, alpha=ALPHA)
