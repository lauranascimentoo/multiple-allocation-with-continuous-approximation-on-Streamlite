# 06 — Experimentos

Referência: commit 71bcb2e

## Scripts de execução
| Script | Roda | Parâmetros | Salva | Estado |
|---|---|---|---|---|
| `utils/tabela_alpha.py` | MT e MAC (`run_model`) para cada α; `executar_comparacao`; uma linha por α | `ALPHAS=[0,0.1,0.3,0.5,0.75,1]`, `INSTANCE=data/SPdata/sp11_instancia_ordenada.txt`, `N_LIMIT=11`, `P=5`, `TIME_LIMIT=300` (`:10-14`) | `outputs/tabela_alpha_indicadores.csv`: `;`, vírgula decimal, 4 casas, `utf-8-sig` (`:151-184`). Valores comparados antes do arredondamento | **Roda** (grupo C, 2026-12-06): `INSTANCE` aponta para `sp11_intermediarias_instancia_completa.txt`; gap `None` vira NaN (`_gap_percentual`, `:26-28`). Alphas fora da grade planejada |
| `test.py` | MT em instâncias CAB (`data/CABdata/*`, `okelly.txt`, `CAB25.txt`) via `solve_multiple_allocation_normal` | `--p`, `--alpha`, `--n`, `--time-limit`; padrão `15.3.4`, p=3, α=0,4, 300 s | só stdout | Manual, sem asserts; os "ótimos de referência" (`:26-31`) não são comparados |
| `app_streamlit.py` | uma execução por clique | instância, nº de nós, p, α, `time_limit` (barra lateral) | `outputs/sp_solution_{modelo}.png`; resultados na sessão | Funciona; sem Q |
Ainda não existe script de grade (ver abaixo).

## CSV de `tabela_alpha.py` — 30 colunas (`:87-136`)
| Coluna | Significado | Fonte |
|---|---|---|
| `alpha` | α usado nos dois modelos | `ALPHAS` |
| `I1 - Hubs comuns` | |H_T ∩ H_AC| | `indicador1_hubs_comuns` |
| `I2 - Jaccard` | índice de Jaccard dos hubs | `indicador2_jaccard` |
| `I3 - Demanda realocada (%)`, `I3 - Pares alterados` | % do fluxo com rota diferente; nº de pares alterados | `indicador3_demanda_realocada` |
| `I4 - Distância coleta/entrega/total` `T` e `AC` (6 colunas) | distância haversine média ponderada (km) | `indicador4_distancia_acesso` |
| `I5 - Custo coleta/entrega/inter-hub/total/por pacote` `T` e `AC` (10 colunas) | custo AC da solução; mesma regra nas duas | `indicador5_perfil_custos` |
| `I6 - Benefício AC (%)` | `100·(C_T−C_AC)/C_T` | `indicador6_beneficio` |
| `I7 - Tempo T/AC (s)`, `I7 - Gap T/AC (%)` | `runtime` do Gurobi; `100·MIPGap` | `indicador7_tempo_gap` |
| `Objetivo T`, `Objetivo AC` | `ObjVal`; T em km·pacote, AC em custo AC (escalas diferentes) | `run_model` |
| `Status T`, `Status AC` | "Ótimo", "Limite de tempo" ou "Status n" | `_status` (`:17-23`) |
`C_AC_ST`, `C_AC_SAC` e `B_AC` correspondem a `I5 - Custo total T`, `I5 - Custo total AC` e `I6`; **não há colunas com esses nomes**.

## CSV gerado × planilha "Comparação T-AC"
| | `tabela_alpha.py` | Planilha (aba `tabela_alpha_indicadores`) |
|---|---|---|
| Colunas | 30 | 44 |
| I1–I7, Objetivo, Status | sim | sim |
| **I8** (3 col. por modelo), **I9** (3), **I10** (1) | **não** (14 colunas ausentes) | sim |
| Alphas | 0; 0,1; 0,3; 0,5; 0,75; 1 (código atual) | antigos (0; 0,1; 0,3…) |
| Instância | 11 nós (arquivo inexistente) | 11 nós, p=5 (instância antiga) |
Nenhum commit gera I8–I10 (ver `04_indicadores.md`). Os CSVs antigos de 20/10 (`tabela_alpha_{com,sem}_alpha2.csv`) foram movidos para `outputs/antigos/` usam outro formato (`C_AC(S_T)`, `B_AC (%)`…).

## Grade planejada — NÃO IMPLEMENTADA
| Eixo | Valores |
|---|---|
| p | {2, 3, 4, 5} |
| α | {0,2; 0,5; 0,8} |
| Q | {Q_base/2, Q_base, 2·Q_base} |
Plano: o MT não depende de Q, então resolve-se **uma vez por (p, α)** e a solução é reavaliada com as matrizes AC de cada Q (`indicador5_perfil_custos`). O MAC é resolvido por (p, α, Q). Cada comparação varia um parâmetro e fixa os outros. Pré-requisitos ausentes: `Q_base` (definido num único lugar, com justificativa), parametrização de Q na geração de `c_col`/`c_ent`, seleção automática de casos "redes parecidas/diferentes" (por I1/I2/I3), VRP/CVRP por hub. Ver `07_pendencias.md`.

## Execuções registradas
`Logs/gurobi_execucoes.log` só tem execuções de 11 nós. Não há registro da instância de 53 nós com a relaxação.
