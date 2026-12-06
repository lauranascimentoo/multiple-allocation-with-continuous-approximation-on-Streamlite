"""Formato da tabela de indicadores por alpha (utils/tabela_alpha.py)."""
from math import isclose

import pytest

from utils import tabela_alpha as ta

COLUNAS_FINAIS = ["Objetivo T", "Objetivo AC", "Status T", "Status AC", "C_AC_ST", "C_AC_SAC", "B_AC (%)"]
COLUNAS_I8_I10 = [
    "I8 - Dois hubs T (%)", "I8 - Um hub T (%)", "I8 - Volume dois hubs T",
    "I8 - Dois hubs AC (%)", "I8 - Um hub AC (%)", "I8 - Volume dois hubs AC",
    "I9 - Arcos usados T", "I9 - Arco principal T", "I9 - Volume arco principal T",
    "I9 - Arcos usados AC", "I9 - Arco principal AC", "I9 - Volume arco principal AC",
    "I10 - Distância inter-hub T", "I10 - Distância inter-hub AC",
]


def test_alphas_crescentes_e_incluem_os_antigos():
    assert ta.ALPHAS == sorted(ta.ALPHAS)
    assert ta.ALPHAS == [0, 0.1, 0.2, 0.3, 0.5, 0.75, 0.8, 1]
    assert {0, 0.1, 0.3, 0.5, 0.75, 1} <= set(ta.ALPHAS)


def test_escrever_csv_formato_excel(tmp_path):
    linhas = [{"alpha": 0.5, "x": float("nan"), "texto": "1->2", "n": 3}]
    caminho = tmp_path / "t.csv"
    ta.escrever_csv(caminho, linhas)
    bruto = caminho.read_bytes()
    assert bruto.startswith(b"\xef\xbb\xbf")  # UTF-8 com BOM
    assert bruto.decode("utf-8-sig").splitlines() == ["alpha;x;texto;n", "0,5000;;1->2;3"]


@pytest.mark.gurobi
def test_colunas_ordem_e_b_ac_igual_i6(monkeypatch, tmp_path):
    pytest.importorskip("gurobipy")
    import multiple_allocation
    from utils import run_model as rm

    monkeypatch.setattr(rm, "OUTPUTS_DIR", tmp_path)
    monkeypatch.setattr(multiple_allocation, "write_execution_log", lambda *a, **k: None)
    monkeypatch.setattr(ta, "ALPHAS", [0.5])
    (linha,) = ta.gerar()

    chaves = list(linha)
    i_gap_ac = chaves.index("I7 - Gap AC (%)")
    assert chaves[i_gap_ac + 1: i_gap_ac + 1 + len(COLUNAS_I8_I10)] == COLUNAS_I8_I10
    assert chaves[-len(COLUNAS_FINAIS):] == COLUNAS_FINAIS
    # B_AC calculado direto de C_AC_ST e C_AC_SAC, comparado antes de arredondar
    assert linha["C_AC_ST"] == linha["I5 - Custo total T"]
    assert linha["C_AC_SAC"] == linha["I5 - Custo total AC"]
    assert isclose(linha["B_AC (%)"], linha["I6 - Benefício AC (%)"], rel_tol=1e-9)
    assert isclose(linha["B_AC (%)"], 100 * (linha["C_AC_ST"] - linha["C_AC_SAC"]) / linha["C_AC_ST"], rel_tol=1e-12)
