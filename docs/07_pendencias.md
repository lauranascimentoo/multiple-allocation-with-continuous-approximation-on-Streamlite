# 07 — Pendências conhecidas

Referência: commit 2a9aa07

Auditoria de 2026-12-06 (commit-base `2a9aa07`). **Passo do plano:** P1 = corrigir bugs que afetam resultados; P2 = completar o que a reunião exige; P3 = limpeza e manutenção.

| # | Pendência | Arquivo:linha | Impacto | Passo |
|---|---|---|---|---|
| 1 | Filtro `x > 0.5` com x relaxado (`x_values`, `selected_routes`) | `multiple_allocation.py:173`, `:181` | x fracionário (empate) é descartado: I3/I4/I5/I8/I9 subestimam fluxo, sem aviso. Hoje os 110 pares somam 1 | P1 |
| 2 | x sem `lb=0.0, ub=1.0` | `multiple_allocation.py:97` | equivalente por Σx=1, mas diverge do pedido de 28/10 | P1 |
| 3 | Retornos com 3 valores (esperados 4) | `multiple_allocation.py:72`, `:161`, `:166` | `run_model` falha no desempacotamento e mascara o erro real | P1 |
| 4 | `tabela_alpha.py` com instância inexistente e alphas antigos | `utils/tabela_alpha.py:10-11` | script não roda; grade fora de {0,2; 0,5; 0,8}; sem colunas `C_AC_ST/C_AC_SAC/B_AC`; sem I8–I10 | P1 |
| 5 | Submódulo `sp_spatial_gravity_model` vazio (gitlink sem `.gitmodules`) | raiz | `w_ij`, `c_col`, `c_ent`, A_i, N_i, demanda municipal não reproduzíveis | P2 |
| 6 | **Parâmetros lidos mas nunca usados**: `gamma`, `T`, `rho_*`, `beta_*`, `Q_col`, `Q_ent`, `Q_hub`, `ckm_hub` e os **escalares** `params["c_col"]`, `params["c_ent"]`. As **matrizes** `c_col[(i,k)]` e `c_ent[(m,j)]` são usadas (objetivo do MAC, I5) | `utilidades.py:70-76`, `:68` | Q não influencia nenhuma conta; só `c_hub` entra (`:96-100`). Qualquer alteração desses valores no arquivo não muda resultado | P2 |
| 7 | Q não parametrizável; `Q_base` inexistente | — | impossível a grade em Q | P2 |
| 8 | Sem script da grade p×α×Q, sem reaproveitar o MT, sem seleção de casos parecidos/diferentes | — | ver `06_experimentos.md` | P2 |
| 9 | VRP/CVRP inexistente | — | sem benchmarks nem CVRP por hub; `Q_col/Q_ent` são globais | P2 |
| 10 | I8, I9, I10 fora da comparação (I8/I9 só no app; I10 não implementado, definição a confirmar, provável: média da distância inter-hub ponderada pelo fluxo) | `app_streamlit.py:191`, `:232` | CSV sem 14 colunas da planilha | P2 |
| 11 | I7 sem `NodeCount` | `indicadores_de_comparacao.py:138-141` | esforço computacional só por tempo e gap | P2 |
| 12 | Instância de 53 nós sem execução registrada; composição dos 53 nós (regiões imediatas, IBGE 2017) não verificável no repositório | `data/SPdata/sp53_...` | — | P2 |
| 13 | Mapa fixo nas 11 regiões e título fixo "Solução SP - 11 regiões" | `utilidades.py:259`, `utils/run_model.py:93` | figura enganosa na instância de 53 nós | P2 |
| 14 | App: sem MT e MAC lado a lado, sem seletor de Q, PNG com nome fixo, default `"50.3"` inexistente | `app_streamlit.py:365`, `:601`; `utils/run_model.py:86` | figura pode ficar defasada | P2 |
| 15 | Parâmetros espalhados: α=0,75 (`utilidades.py:25`; `app_streamlit.py:12,90,414`), p=5 (`utilidades.py:102`; `app_streamlit.py:18`), `time_limit` 300 | vários | sem configuração central | P3 |
| 16 | `Logs/gurobi.log` com caminho fixo relativo | `multiple_allocation.py:74-75` | Teste 3 e execuções paralelas escrevem no mesmo arquivo | P3 |
| 17 | `pytest` fora do `requirements.txt` | `requirements.txt` | instalação manual | P3 |
| 18 | Código morto: `SOLVERS` (`run_model.py:12`), `common_args` (`:46`), `single_allocation.py`, ramo `single` de `estimate_size`, `#/ 1000` | vários | — | P3 |
| 19 | `run_model` usa `os.chdir`/`os.environ` globais | `utils/run_model.py:25-34` | não seguro em paralelo | P3 |
| 20 | README desatualizado; `test.py` não é teste automatizado | `README.md`, `test.py` | — | P3 |
| 21 | Resultado salvo não registra caminho da instância nem `n_limit` | `utils/run_model.py:126-152` | reprodução incompleta | P3 |
