"""Extração de x_values e selected_routes (multiple_allocation._extrair_solucao).

Sem Gurobi: a função é pura. Importar multiple_allocation exige apenas o pacote
gurobipy instalado (import), não licença.
"""
from math import isclose

import pytest

pytest.importorskip("gurobipy")

from multiple_allocation import _extrair_solucao  # noqa: E402
from utils.indicadores_de_comparacao import indicador5_perfil_custos  # noqa: E402

FLOW = {(1, 2): 10.0, (2, 1): 4.0}


def _completo(par_ij, rotas):
    """x do par dado + rota unica para o outro par, para a soma ser 1 em todos."""
    x = {(2, 1, 1, 1): 1.0} if par_ij == (1, 2) else {(1, 2, 1, 1): 1.0}
    x.update({(par_ij[0], par_ij[1], k, m): v for (k, m), v in rotas.items()})
    return x


def test_x_fracionario_fica_em_x_values_e_custo_e_media_ponderada(data_11):
    d = data_11
    w = d["flow"][(1, 2)]
    x = {(1, 2, 1, 1): 0.5, (1, 2, 1, 2): 0.5}
    x_values, _ = _extrair_solucao(x, {(1, 2): w})
    assert x_values == x

    perfil = indicador5_perfil_custos(x_values, {(1, 2): w}, d["c_col"], d["c_ent"], d["c_hub"])
    rota_a = d["c_col"][(1, 1)] + d["c_hub"][(1, 1)] + d["c_ent"][(1, 2)]
    rota_b = d["c_col"][(1, 1)] + d["c_hub"][(1, 2)] + d["c_ent"][(2, 2)]
    esperado = w * (0.5 * rota_a + 0.5 * rota_b)
    assert isclose(perfil["custo_total"], esperado, rel_tol=1e-9, abs_tol=1e-6)
    # com o filtro antigo (> 0.5) o par inteiro sumiria e o custo seria 0
    assert perfil["custo_total"] > 0


def test_selected_routes_escolhe_maior_x():
    x = _completo((1, 2), {(3, 3): 0.3, (2, 2): 0.7})
    _, rotas = _extrair_solucao(x, FLOW)
    assert rotas[(1, 2)] == (2, 2)
    assert rotas[(2, 1)] == (1, 1)


def test_selected_routes_empate_escolhe_primeira_em_ordem_de_chave():
    x = _completo((1, 2), {(3, 1): 0.5, (2, 3): 0.5})
    _, rotas = _extrair_solucao(x, FLOW)
    assert rotas[(1, 2)] == (2, 3)  # (2,3) < (3,1)


def test_soma_diferente_de_um_levanta_value_error():
    x = _completo((1, 2), {(1, 1): 0.5})  # soma 0,5 no par (1,2)
    with pytest.raises(ValueError, match=r"\(1, 2\)"):
        _extrair_solucao(x, FLOW)


def test_par_sem_nenhuma_rota_levanta_value_error():
    with pytest.raises(ValueError):
        _extrair_solucao({(2, 1, 1, 1): 1.0}, FLOW)


def test_valores_minusculos_sao_descartados():
    x = _completo((1, 2), {(1, 1): 1.0, (2, 2): 1e-12})
    x_values, rotas = _extrair_solucao(x, FLOW)
    assert (1, 2, 2, 2) not in x_values
    assert x_values[(1, 2, 1, 1)] == 1.0
    assert rotas[(1, 2)] == (1, 1)
