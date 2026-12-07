"""Tabela de indicadores por alpha (formato da planilha "Comparação T-AC").

C_AC é o CUSTO TOTAL (coleta + inter-hub + entrega) de uma solução avaliada pela
função de custo AC (matrizes c_col, c_hub e c_ent do MAC). Não é o custo de acesso.
  C_AC_ST  = C_AC da solução do MT   (= "I5 - Custo total T")
  C_AC_SAC = C_AC da solução do MAC  (= "I5 - Custo total AC")
  B_AC (%) = 100 * (C_AC_ST - C_AC_SAC) / C_AC_ST
"""
import csv
import math
import sys
from datetime import date

import multiple_allocation_normal
from configs.paths import OUTPUTS_DIR
from configs.parametros import GRADE_ALPHA, INSTANCIA_PADRAO, P_PADRAO, TIME_LIMIT_PADRAO
from utils import run_model as run_model_module
from utils.indicadores_de_comparacao import executar_comparacao

ALPHAS = list(GRADE_ALPHA)
INSTANCE = {"relative_path": INSTANCIA_PADRAO}
N_LIMIT = 11
P = P_PADRAO
TIME_LIMIT = TIME_LIMIT_PADRAO


def _status(solucao):
    from gurobipy import GRB

    return {
        GRB.OPTIMAL: "Ótimo",
        GRB.TIME_LIMIT: "Limite de tempo",
    }.get(solucao["model_status"], f"Status {solucao['model_status']}")


def _gap_percentual(gap):
    """Gap em %; vazio (NaN) se o solver nao informou o gap (None)."""
    return float("nan") if gap is None else 100 * gap


def executar(alpha):
    resultados = {}

    for modelo in ("multiple_normal", "multiple_ca"):
        resultados[modelo] = run_model_module.run_model(
            model_name=modelo,
            instance=INSTANCE,
            n_limit=N_LIMIT,
            override_p=P,
            alpha=alpha,
            time_limit=TIME_LIMIT,
        )

        if not resultados[modelo]["ok"]:
            raise RuntimeError(
                f"alpha={alpha}, modelo={modelo}: "
                f"{resultados[modelo].get('error') or 'sem solução válida'}"
            )

    return resultados["multiple_normal"], resultados["multiple_ca"]


def gerar():
    linhas = []

    for alpha in ALPHAS:
        print(f"\nExecutando alpha = {alpha}...")

        sol_t, sol_ac = executar(alpha)

        ind = executar_comparacao(sol_t, sol_ac, alpha=alpha)

        # Indicador 1: Hubs coincidentes
        i1 = ind["indicador_1"]["hubs_comuns"]

        # Indicador 2: Índice de Jaccard
        i2 = ind["indicador_2"]["jaccard"]

        # Indicador 3: Demanda realocada
        i3 = ind["indicador_3"]

        # Indicador 4: Distâncias médias de acesso
        i4_t = ind["indicador_4"]["tradicional"]
        i4_ac = ind["indicador_4"]["aproximacao_continua"]

        # Indicador 5: Perfil de custos
        i5_t = ind["indicador_5"]["tradicional"]
        i5_ac = ind["indicador_5"]["aproximacao_continua"]

        # Indicador 6: Benefício percentual
        i6 = ind["indicador_6"]["beneficio_percentual"]

        # Indicadores 8, 9 e 10
        i8_t = ind["indicador_8"]["tradicional"]
        i8_ac = ind["indicador_8"]["aproximacao_continua"]
        i9_t = ind["indicador_9"]["tradicional"]
        i9_ac = ind["indicador_9"]["aproximacao_continua"]

        c_ac_st = i5_t["custo_total"]
        c_ac_sac = i5_ac["custo_total"]

        # Indicador 7: Tempo e gap
        i7_t = ind["indicador_7"]["tradicional"]
        i7_ac = ind["indicador_7"]["aproximacao_continua"]

        linha = {
            "alpha": alpha,

            # Indicador 1
            "I1 - Hubs comuns": i1,

            # Indicador 2
            "I2 - Jaccard": i2,

            # Indicador 3
            "I3 - Demanda realocada (%)": i3["percentual_realocada"],
            "I3 - Pares alterados": i3["pares_alterados"],

            # Indicador 4
            "I4 - Distância coleta T": i4_t["distancia_coleta"],
            "I4 - Distância entrega T": i4_t["distancia_entrega"],
            "I4 - Distância total T": i4_t["distancia_total"],

            "I4 - Distância coleta AC": i4_ac["distancia_coleta"],
            "I4 - Distância entrega AC": i4_ac["distancia_entrega"],
            "I4 - Distância total AC": i4_ac["distancia_total"],

            # Indicador 5
            "I5 - Custo coleta T": i5_t["custo_coleta"],
            "I5 - Custo entrega T": i5_t["custo_entrega"],
            "I5 - Custo inter-hub T": i5_t["custo_inter_hub"],
            "I5 - Custo total T": i5_t["custo_total"],
            "I5 - Custo por pacote T": i5_t["custo_por_pacote"],

            "I5 - Custo coleta AC": i5_ac["custo_coleta"],
            "I5 - Custo entrega AC": i5_ac["custo_entrega"],
            "I5 - Custo inter-hub AC": i5_ac["custo_inter_hub"],
            "I5 - Custo total AC": i5_ac["custo_total"],
            "I5 - Custo por pacote AC": i5_ac["custo_por_pacote"],

            # Indicador 6
            "I6 - Benefício AC (%)": i6,

            # Indicador 7
            "I7 - Tempo T (s)": i7_t["tempo"],
            "I7 - Gap T (%)": _gap_percentual(i7_t["gap"]),
            "I7 - Tempo AC (s)": i7_ac["tempo"],
            "I7 - Gap AC (%)": _gap_percentual(i7_ac["gap"]),

            # Indicador 8: uso de hubs (% do volume)
            "I8 - Dois hubs T (%)": i8_t["dois_hubs_pct"],
            "I8 - Um hub T (%)": i8_t["um_hub_pct"],
            "I8 - Volume dois hubs T": i8_t["volume_dois_hubs"],
            "I8 - Dois hubs AC (%)": i8_ac["dois_hubs_pct"],
            "I8 - Um hub AC (%)": i8_ac["um_hub_pct"],
            "I8 - Volume dois hubs AC": i8_ac["volume_dois_hubs"],

            # Indicador 9: arcos inter-hub
            "I9 - Arcos usados T": i9_t["arcos_usados"],
            "I9 - Arco principal T": i9_t["arco_principal"],
            "I9 - Volume arco principal T": i9_t["volume_arco_principal"],
            "I9 - Arcos usados AC": i9_ac["arcos_usados"],
            "I9 - Arco principal AC": i9_ac["arco_principal"],
            "I9 - Volume arco principal AC": i9_ac["volume_arco_principal"],

            # Indicador 10: distância inter-hub por pacote
            "I10 - Distância inter-hub T": ind["indicador_10"]["tradicional"],
            "I10 - Distância inter-hub AC": ind["indicador_10"]["aproximacao_continua"],

            # Informações complementares dos modelos
            "Objetivo T": sol_t["objective"],
            "Objetivo AC": sol_ac["objective"],
            "Status T": _status(sol_t),
            "Status AC": _status(sol_ac),

            # C_AC: custo total pela função AC (não é custo de acesso)
            "C_AC_ST": c_ac_st,
            "C_AC_SAC": c_ac_sac,
            "B_AC (%)": 100 * (c_ac_st - c_ac_sac) / c_ac_st,
        }

        linhas.append(linha)

        print(
            f"Alpha {alpha}: "
            f"I1={i1}, "
            f"I2={i2:.4f}, "
            f"I3={i3['percentual_realocada']:.4f}%, "
            f"I6={i6:.4f}%"
        )

    return linhas


def _formatar(valor):
    """Float com 4 casas e vírgula decimal (arredonda só na escrita); NaN vira vazio."""
    if isinstance(valor, float):
        if math.isnan(valor):
            return ""
        return f"{round(valor, 4):.4f}".replace(".", ",")
    return valor


def escrever_csv(caminho, linhas):
    """CSV para Excel/Google Sheets: separador ';', vírgula decimal, UTF-8 com BOM."""
    with open(caminho, "w", newline="", encoding="utf-8-sig") as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=list(linhas[0].keys()), delimiter=";")
        writer.writeheader()
        for linha in linhas:
            writer.writerow({k: _formatar(v) for k, v in linha.items()})


def main():
    OUTPUTS_DIR.mkdir(exist_ok=True)

    linhas = gerar()

    caminho = OUTPUTS_DIR / "tabela_alpha_indicadores.csv"
    # cópia com parâmetros e data no nome, para não sobrescrever execuções anteriores
    copia = OUTPUTS_DIR / f"tabela_alpha_p{P}_n{N_LIMIT}_{date.today().isoformat()}.csv"
    escrever_csv(caminho, linhas)
    escrever_csv(copia, linhas)

    print(f"\n{'=' * 60}")
    print("TABELA DE INDICADORES GERADA")
    print(f"Arquivo: {caminho}")
    print(f"Cópia: {copia}")
    print(f"Quantidade de alphas: {len(linhas)}")
    print("Quantidade de indicadores: 10")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    sys.exit(main())
