"""Teste 2: rota 1 -> hub 1 -> hub 2 -> 2; alpha aplicado uma única vez.

Fórmula independente: utilidades.py monta c_hub[(k,m)] = alpha * params["c_hub"]
* distance[(k,m)] (0 se k == m). Logo o esperado é
w(1,2) * alpha * params["c_hub"] * distance[(1,2)], sem usar a matriz c_hub.
"""
from math import isclose

import pytest

from utils.indicadores_de_comparacao import indicador5_perfil_custos

TABELA = [(0.75, 249.9526124), (0.50, 166.6350750)]


def _perfil(d):
    flow_par = {(1, 2): d["flow"][(1, 2)]}
    return flow_par, indicador5_perfil_custos(
        {(1, 2, 1, 2): 1.0}, flow_par, d["c_col"], d["c_ent"], d["c_hub"]
    )


@pytest.mark.parametrize("alpha,esperado", TABELA)
def test_inter_hub(data_11_factory, alpha, esperado):
    d = data_11_factory(alpha)
    flow_par, perfil = _perfil(d)
    w = flow_par[(1, 2)]
    independente = w * alpha * d["params"]["c_hub"] * d["distance"][(1, 2)]
    assert isclose(perfil["custo_inter_hub"], esperado, rel_tol=1e-9)
    assert isclose(perfil["custo_inter_hub"], independente, rel_tol=1e-9)
    assert isclose(perfil["custo_coleta"], w * d["c_col"][(1, 1)], rel_tol=1e-9)
    assert isclose(perfil["custo_entrega"], w * d["c_ent"][(2, 2)], rel_tol=1e-9)


def test_alpha_uma_unica_vez(data_11_factory):
    a = _perfil(data_11_factory(0.75))[1]["custo_inter_hub"]
    b = _perfil(data_11_factory(0.5))[1]["custo_inter_hub"]
    assert isclose(a / b, 1.5, rel_tol=1e-9)  # alpha duplo daria 2,25
