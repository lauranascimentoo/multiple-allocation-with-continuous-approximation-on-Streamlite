"""Teste 1: todo o fluxo passa pelo hub 1 (hubs {1..5} abertos, só o 1 usado).

ATENÇÃO: os valores fixos abaixo foram calculados com os parâmetros da instância
em 06/12/2026 (Q_col=Q_ent=20100, c_col=c_ent=1,8, ...). Precisam ser
REGENERADOS quando os parâmetros AC mudarem (ex.: parametrização de Q).
Os valores de 19/10 (total 187.629,69) estão desatualizados.
"""
from math import isclose

import pytest

from utils.indicadores_de_comparacao import indicador5_perfil_custos

KW = dict(rel_tol=1e-9, abs_tol=1e-6)
COLETA = 128702.484587
ENTREGA = 128702.484587
TOTAL = 257404.969173


@pytest.fixture(scope="module")
def caso(data_11):
    d = data_11
    x = {(i, j, 1, 1): 1.0 for (i, j) in d["flow"]}
    manual = sum(
        d["flow"][(i, j)] * v * (d["c_col"][(i, k)] + d["c_hub"][(k, m)] + d["c_ent"][(m, j)])
        for (i, j, k, m), v in x.items()
    )
    perfil = indicador5_perfil_custos(x, d["flow"], d["c_col"], d["c_ent"], d["c_hub"])
    return d, manual, perfil


def test_total_igual_objetivo_manual(caso):
    _, manual, perfil = caso
    assert isclose(perfil["custo_total"], manual, **KW)


def test_valores_fixos(caso):
    _, _, perfil = caso
    assert isclose(perfil["custo_coleta"], COLETA, **KW)
    assert isclose(perfil["custo_entrega"], ENTREGA, **KW)
    assert isclose(perfil["custo_inter_hub"], 0.0, **KW)
    assert isclose(perfil["custo_total"], TOTAL, **KW)


def test_total_e_soma_das_partes(caso):
    _, _, p = caso
    assert isclose(p["custo_total"], p["custo_coleta"] + p["custo_entrega"] + p["custo_inter_hub"], **KW)


def test_custo_por_pacote(caso):
    d, _, p = caso
    assert isclose(p["custo_por_pacote"], p["custo_total"] / sum(d["flow"].values()), **KW)


def test_fluxo_zero_levanta_value_error(data_11):
    d = data_11
    flow0 = {k: 0.0 for k in d["flow"]}
    x = {(i, j, 1, 1): 1.0 for (i, j) in flow0}
    with pytest.raises(ValueError):
        indicador5_perfil_custos(x, flow0, d["c_col"], d["c_ent"], d["c_hub"])


def test_chaves_exatas(caso):
    _, _, p = caso
    assert set(p) == {"custo_coleta", "custo_entrega", "custo_inter_hub", "custo_total", "custo_por_pacote"}
