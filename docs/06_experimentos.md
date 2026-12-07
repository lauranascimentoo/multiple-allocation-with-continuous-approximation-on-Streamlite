# 06 — Experimentos

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

## Scripts de execução
| Script | Roda | Parâmetros | Salva | Estado |
|---|---|---|---|---|
| `utils/tabela_alpha.py` | MT e MAC (`run_model`) para cada α; `executar_comparacao`; uma linha por α | `ALPHAS = list(GRADE_ALPHA)` = [0, 0.1, 0.2, 0.3, 0.5, 0.75, 0.8, 1], `INSTANCE=sp11_intermediarias_instancia_completa.txt`, `N_LIMIT=11`, `P=5`, `TIME_LIMIT=300` (`:20-24`) | `outputs/tabela_alpha_indicadores.csv` e uma cópia `outputs/tabela_alpha_p{P}_n{N}_{AAAA-MM-DD}.csv` (`:213-`) | Roda: `python -m utils.tabela_alpha` (8 linhas, ~10 s) |
| `test.py` | MT em instâncias CAB (`data/CABdata/*`, `okelly.txt`, `CAB25.txt`) via `solve_multiple_allocation_normal` | `--p`, `--alpha`, `--n`, `--time-limit`; padrão `15.3.4`, p=3, α=0,4, 300 s | só stdout | Manual, sem asserts |
| `app_streamlit.py` | uma execução por clique | instância, nº de nós, p, α, `time_limit` (barra lateral) | `outputs/sp_solution_{modelo}.png`; resultados na sessão | Funciona; sem Q |

## CSV de `tabela_alpha.py`
Formato (`escrever_csv`, `:204`): separador `;`, vírgula decimal, 4 casas (arredonda só ao escrever, depois das comparações), `utf-8-sig` (BOM) para Excel/Google Sheets. NaN vira célula vazia. Colunas, nesta ordem (47):
| Bloco | Colunas | Significado |
|---|---|---|
| 1 | `alpha` | α usado nos dois modelos |
| 2 | `I1 - Hubs comuns`, `I2 - Jaccard` | hubs em comum; Jaccard |
| 3 | `I3 - Demanda realocada (%)`, `I3 - Pares alterados` | % do fluxo que mudou de rota; nº de pares |
| 4 | `I4 - Distância coleta/entrega/total` `T` e `AC` (6) | distância haversine média ponderada (km) |
| 5 | `I5 - Custo coleta/entrega/inter-hub/total/por pacote` `T` e `AC` (10) | custo pela função AC, mesma regra nas duas |
| 6 | `I6 - Benefício AC (%)` | `100·(C_T−C_AC)/C_T` |
| 7 | `I7 - Tempo T/AC (s)`, `I7 - Gap T/AC (%)` | `runtime`; `100·MIPGap` (vazio se `None`) |
| 8 | `I8 - Dois hubs/Um hub (%)`, `I8 - Volume dois hubs`, `T` e `AC` (6) | uso de hubs por volume |
| 9 | `I9 - Arcos usados`, `Arco principal`, `Volume arco principal`, `T` e `AC` (6) | arcos inter-hub |
| 10 | `I10 - Distância inter-hub T/AC` (2) | km por pacote; vazio se não há rota com dois hubs |
| 11 | `Objetivo T`, `Objetivo AC` | `ObjVal` (T em km·pacote; AC em custo AC) |
| 12 | `Status T`, `Status AC` | "Ótimo", "Limite de tempo" ou "Status n" |
| 13 | `C_AC_ST`, `C_AC_SAC`, `B_AC (%)` | custo total AC do MT e do MAC; benefício calculado direto |
Planilha "Comparação T-AC" e CSV têm as mesmas 44 primeiras colunas, na mesma ordem. Os CSVs antigos de 20/10 (`tabela_alpha_{com,sem}_alpha2.csv`) estão em `outputs/antigos/`.

## Grade planejada — NÃO IMPLEMENTADA
| Eixo | Valores |
|---|---|
| p | {2, 3, 4, 5} |
| α | {0,2; 0,5; 0,8} |
| Q | {Q_base/2, Q_base, 2·Q_base} |
**Status: não implementada.** Plano: o MT não depende de Q, então resolve-se **uma vez por (p, α)** e a solução é reavaliada com as matrizes AC de cada Q (`indicador5_perfil_custos`). O MAC é resolvido por (p, α, Q). Cada comparação varia um parâmetro e fixa os outros. Pré-requisitos ausentes: `Q_base` (definido num único lugar, com justificativa), parametrização de Q na geração de `c_col`/`c_ent`, seleção automática de casos "redes parecidas/diferentes" (por I1/I2/I3), VRP/CVRP por hub. Ver `07_pendencias.md`.

## Execuções registradas
`Logs/gurobi_execucoes.log` só tem execuções de 11 nós. Não há registro da instância de 53 nós com a relaxação.
