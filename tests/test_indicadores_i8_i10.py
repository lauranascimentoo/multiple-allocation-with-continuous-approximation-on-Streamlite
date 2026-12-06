"""I8, I9 e I10 com soluções manuais pequenas (sem Gurobi)."""
import math
from math import isclose

import pytest

from utils.indicadores_de_comparacao import (
    agregar_arcos,
    indicador8_uso_hubs,
    indicador9_arcos_interhub,
    indicador10_distancia_interhub,
)

FLOW = {(1, 2): 10.0, (2, 1): 4.0, (1, 3): 6.0}
DIST = {(a, b): 0.0 if a == b else 100.0 * abs(a - b) for a in (1, 2, 3) for b in (1, 2, 3)}
KW = dict(rel_tol=1e-9, abs_tol=1e-9)


def _todo_pelo_hub1():
    return {(i, j, 1, 1): 1.0 for (i, j) in FLOW}


def test_um_hub_i8_zero_e_cem_por_cento():
    r = indicador8_uso_hubs(_todo_pelo_hub1(), FLOW)
    assert isclose(r["dois_hubs_pct"], 0.0, **KW)
    assert isclose(r["um_hub_pct"], 100.0, **KW)
    assert r["volume_dois_hubs"] == 0


def test_um_hub_sem_arcos_e_i10_nan():
    x = _todo_pelo_hub1()
    r = indicador9_arcos_interhub(x, FLOW)
    assert r["arcos_usados"] == 0
    assert r["arco_principal"] is None
    assert r["volume_arco_principal"] == 0.0
    assert math.isnan(indicador10_distancia_interhub(x, FLOW, DIST))


def test_uma_rota_1_para_2():
    x = _todo_pelo_hub1()
    del x[(1, 2, 1, 1)]
    x[(1, 2, 1, 2)] = 1.0  # par (1,2) por hub 1 -> hub 2
    i8 = indicador8_uso_hubs(x, FLOW)
    assert isclose(i8["dois_hubs_pct"], 100 * 10 / 20, **KW)
    assert isclose(i8["um_hub_pct"], 50.0, **KW)
    assert isclose(i8["volume_dois_hubs"], 10.0, **KW)
    i9 = indicador9_arcos_interhub(x, FLOW)
    assert i9 == {"arcos_usados": 1, "arco_principal": "1->2", "volume_arco_principal": 10.0}
    # I10 = Σ w·x·d(k,m) sobre rotas k != m, dividido pelo volume TOTAL (20)
    assert isclose(indicador10_distancia_interhub(x, FLOW, DIST), 10.0 * 100.0 / 20.0, **KW)


def test_x_fracionario_divide_o_volume():
    x = {(1, 2, 1, 1): 0.5, (1, 2, 1, 2): 0.5, (2, 1, 1, 1): 1.0, (1, 3, 1, 1): 1.0}
    assert isclose(indicador8_uso_hubs(x, FLOW)["volume_dois_hubs"], 5.0, **KW)
    assert indicador9_arcos_interhub(x, FLOW)["volume_arco_principal"] == pytest.approx(5.0)


def test_arco_principal_empate_escolhe_a_primeira_chave():
    flow = {(1, 2): 5.0, (2, 3): 5.0}
    x = {(1, 2, 2, 3): 1.0, (2, 3, 1, 2): 1.0}
    assert indicador9_arcos_interhub(x, flow)["arco_principal"] == "1->2"


def test_volume_zero_levanta_value_error():
    with pytest.raises(ValueError):
        indicador8_uso_hubs({(1, 2, 1, 2): 1.0}, {(1, 2): 0.0})
    with pytest.raises(ValueError):
        indicador10_distancia_interhub({(1, 2, 1, 2): 1.0}, {(1, 2): 0.0}, DIST)


def test_agregar_arcos_ignora_trechos_com_inicio_igual_ao_fim():
    arcos = agregar_arcos({(1, 2, 1, 1): 1.0}, FLOW)
    # coleta 1->1 e inter-hub 1->1 ignorados; só a entrega hub 1 -> destino 2
    assert arcos == {("Entrega: hub → spoke", 1, 2): 10.0}
