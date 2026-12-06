"""I8, I9 e I10 contra a planilha "Comparação T-AC" (alpha=0, p=5, 11 nós). Gurobi."""
import pytest

pytestmark = pytest.mark.gurobi

pytest.importorskip("gurobipy")

from conftest import INSTANCE_REL  # noqa: E402
from utils import run_model as rm  # noqa: E402
from utils.indicadores_de_comparacao import executar_comparacao  # noqa: E402

# O gabarito vem arredondado (ex.: 4,892 para 4,8920253...): os percentuais usam
# abs=5e-4 (meia unidade da última casa de "95,108"); volumes e distâncias usam
# rel=1e-6. Valores da planilha, gerados com os parâmetros de 06/12/2026. Regenerar se os
# parâmetros AC mudarem.
GABARITO = {
    "tradicional": {
        "i8": (95.108, 4.892, 95107.9747),
        "i9": (20, "1->2", 21150.1527),
        "i10": 125.0184,
    },
    "aproximacao_continua": {
        "i8": (78.0843, 21.9157, 78084.2762),
        "i9": (20, "1->2", 31215.2201),
        "i10": 106.6957,
    },
}


@pytest.fixture(scope="module")
def ind(tmp_path_factory):
    import multiple_allocation

    mp = pytest.MonkeyPatch()
    mp.setattr(rm, "OUTPUTS_DIR", tmp_path_factory.mktemp("outputs"))
    mp.setattr(multiple_allocation, "write_execution_log", lambda *a, **k: None)
    try:
        t = rm.run_model("multiple_normal", {"relative_path": INSTANCE_REL}, 11, 5, 0.0, 300)
        ac = rm.run_model("multiple_ca", {"relative_path": INSTANCE_REL}, 11, 5, 0.0, 300)
        assert t["ok"] and ac["ok"]
        return executar_comparacao(t, ac, alpha=0.0)
    finally:
        mp.undo()


@pytest.mark.parametrize("modelo", ["tradicional", "aproximacao_continua"])
def test_i8_i9_i10_batem_com_a_planilha(ind, modelo):
    g = GABARITO[modelo]
    i8 = ind["indicador_8"][modelo]
    assert i8["dois_hubs_pct"] == pytest.approx(g["i8"][0], abs=5e-4)
    assert i8["um_hub_pct"] == pytest.approx(g["i8"][1], abs=5e-4)
    assert i8["volume_dois_hubs"] == pytest.approx(g["i8"][2], rel=1e-6)
    i9 = ind["indicador_9"][modelo]
    assert i9["arcos_usados"] == g["i9"][0]
    assert i9["arco_principal"] == g["i9"][1]
    assert i9["volume_arco_principal"] == pytest.approx(g["i9"][2], rel=1e-6)
    assert ind["indicador_10"][modelo] == pytest.approx(g["i10"], rel=1e-6)
