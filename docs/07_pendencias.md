# 07 — Pendências conhecidas

Referência: commit b335f6b + alterações do passo 3 (ainda não commitadas)

Auditoria de 2026-12-06 (commit-base `2a9aa07`). **Passo do plano:** P1 = corrigir bugs que afetam resultados; P2 = completar o que a reunião exige; P3 = limpeza e manutenção.

| # | Pendência | Arquivo:linha | Impacto | Passo |
|---|---|---|---|---|
| 1 | **Duas versões da instância e duas leituras de `c_ent`.** (i) `sp11_instancia_ordenada.txt` (até 11/2026: `rho=2`, `Q=650`, `beta=1.15`, `Q_hub=32000`, `ckm_hub=6,01`) com `c_ent[(k,j)]` lido sem transposição: Teste 19/10 total 187.629,69 e custo AC ≈ 98.235 em α=0 (aba "tabela_antiga"); (ii) arquivo atual (`rho=0`, `Q=20100`, `beta=5.15`, `Q_hub=50000`, `ckm_hub=7,01`) com `c_ent[(k,j)] = original[(j,k)]`: total 257.404,97. As cifras 98.235/187.629 pertencem à mesma instância antiga (ótimo × tudo pelo hub 1). Qual segue as instruções de 10/11 **não é verificável** (o gerador está fora do repositório); o arquivo atual é o único posterior a 10/11 (`ba70111`, 16/11) | `data/SPdata/`, `utilidades.py:87`; commits `ba70111`, `2a9aa07` | resultados antigos e novos não são comparáveis | P2 |
| 2 | **`c_ent` é a mesma matriz que `c_col`.** No arquivo, as matrizes `c_col` e `c_ent` são idênticas (diferença máxima 0), assim como `d_acesso_*`, `d_interno_*` e todos os parâmetros `_col`/`_ent` (`rho=0`, `Q=20100`, `beta=5.15`, `c=1,8`). Com a leitura transposta, `c_ent[(m,j)] = c_col[(j,m)]` e, com `flow` simétrico, coleta e entrega totais coincidem sempre que as rotas são simétricas; no α=1 do MT (solução assimétrica) diferem (123.525,54 × 122.477,22). Indica que o gerador usa os mesmos parâmetros para coleta e entrega; confirmar se é intencional | `utilidades.py:86-87`, instância | custo de coleta = custo de entrega nas tabelas | P2 |
| 3 | **Empate do MT em α=1 e `MIPGap` padrão.** Com α=1 (`c_hub` = distância), as rotas `i→i→m→j` e `i→m→m→j` custam o mesmo no MT; o solver devolve uma delas e o custo AC da solução do MT varia com `Seed` (246.007,12 / 246.326,74 / 246.659,87 com `Seed` = 0 / 1 / 3, mesmo objetivo 14.124.809,2135, mesmos hubs). Três execuções com os parâmetros padrão deram o mesmo resultado (246.007,12). O `MIPGap` padrão (1e-4) também aceita "Ótimo" com gap > 0 (1,9e-5 no α=1) | `multiple_allocation.py:112`, `utils/tabela_alpha.py` | `C_AC_ST` e B_AC em α=1 podem mudar com Seed, versão do Gurobi ou máquina | P1 |
| 4 | Submódulo `sp_spatial_gravity_model` vazio (gitlink sem `.gitmodules`) | raiz | `w_ij`, `c_col`, `c_ent`, A_i, N_i, demanda municipal não reproduzíveis | P2 |
| 5 | **Parâmetros lidos mas nunca usados**: `gamma`, `T`, `rho_*`, `beta_*`, `Q_col`, `Q_ent`, `Q_hub`, `ckm_hub` e os **escalares** `params["c_col"]`, `params["c_ent"]`. As **matrizes** `c_col[(i,k)]` e `c_ent[(m,j)]` são usadas (objetivo do MAC, I5) | `utilidades.py:70-76`, `:68` | Q não influencia nenhuma conta; só `c_hub` entra (`:96-100`). Qualquer alteração desses valores no arquivo não muda resultado | P2 |
| 6 | Q não parametrizável; `Q_base` inexistente | — | impossível a grade em Q | P2 |
| 7 | Sem script da grade p×α×Q, sem reaproveitar o MT, sem seleção de casos parecidos/diferentes | — | ver `06_experimentos.md` | P2 |
| 8 | VRP/CVRP inexistente | — | sem benchmarks nem CVRP por hub; `Q_col/Q_ent` são globais | P2 |
| 9 | I7 sem `NodeCount` | `indicadores_de_comparacao.py:138-141` | esforço computacional só por tempo e gap | P2 |
| 10 | Instância de 53 nós sem execução registrada; composição dos 53 nós (regiões imediatas, IBGE 2017) não verificável no repositório | `data/SPdata/sp53_...` | — | P2 |
| 11 | Mapa fixo nas 11 regiões e título fixo "Solução SP - 11 regiões" | `utilidades.py:259`, `utils/run_model.py:93` | figura enganosa na instância de 53 nós | P2 |
| 12 | App: sem MT e MAC lado a lado, sem seletor de Q, PNG com nome fixo, default `"50.3"` inexistente | `app_streamlit.py:354`, `:590`; `utils/run_model.py:86` | figura pode ficar defasada | P2 |
| 13 | Parâmetros espalhados: α=0,75 (`utilidades.py:25`; `app_streamlit.py:12,90,403`), p=5 (`utilidades.py:102`; `app_streamlit.py:18`), `time_limit` 300 | vários | sem configuração central | P3 |
| 14 | `Logs/gurobi.log` com caminho fixo relativo | `multiple_allocation.py:111-112` | Teste 3 e execuções paralelas escrevem no mesmo arquivo | P3 |
| 15 | Código morto: `SOLVERS` (`run_model.py:12`), `common_args` (`:46`), `single_allocation.py`, ramo `single` de `estimate_size`, `#/ 1000` | vários | — | P3 |
| 16 | `run_model` usa `os.chdir`/`os.environ` globais | `utils/run_model.py:25-34` | não seguro em paralelo | P3 |
| 17 | `test.py` não é teste automatizado (o README já foi corrigido) | `README.md`, `test.py` | — | P3 |
| 18 | Resultado salvo não registra caminho da instância nem `n_limit` | `utils/run_model.py:126-152` | reprodução incompleta | P3 |
