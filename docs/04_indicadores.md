# 04 — Indicadores

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

Todos em `utils/indicadores_de_comparacao.py`, agregados por `comparar_solucoes` (`:244`) e chamados por `executar_comparacao` (`:297`), que valida `ok`, `params`, α e a igualdade de `flow`, `c_col`, `c_ent`, `c_hub_matrix` entre as duas soluções.

**Regra comum:** I5 e I6 avaliam MT e MAC com as **mesmas matrizes AC** (de `solucao_ac`), pela mesma função. **I4 usa distância haversine**, não custo.

| ID | Colunas no CSV (`tabela_alpha.py`) | O que mede | Fórmula no código | Função | Unidade | Status |
|---|---|---|---|---|---|---|
| I1 | `I1 - Hubs comuns` | Hubs abertos nos dois modelos | `|H_T ∩ H_AC|` | `indicador1_hubs_comuns` (:28) | nº | implementado |
| I2 | `I2 - Jaccard` | Similaridade dos conjuntos de hubs | `|∩| / |∪|` (0 se união vazia) | `indicador2_jaccard` (:32) | [0,1] | implementado |
| I3 | `I3 - Demanda realocada (%)`, `I3 - Pares alterados` | Fluxo cuja rota mudou | `100·½·Σ_ij w_ij·Σ_km|x_T−x_AC| / Σ w_ij`; pares com diferença > 1e-9 | `indicador3_demanda_realocada` (:44) | % ; nº | implementado |
| I4 | `I4 - Distância coleta/entrega/total T e AC` | Distância média ponderada até o primeiro/desde o último hub | `Σ d_ik·w_ij·x / Σ w` (coleta), `Σ d_mj·w_ij·x / Σ w` (entrega) | `indicador4_distancia_acesso` (:68) | km | implementado (haversine) |
| I5 | `I5 - Custo coleta/entrega/inter-hub/total/por pacote T e AC` | Perfil de custos | `Σ w·x·c_col[i,k]`, `Σ w·x·c_ent[m,j]`, `Σ w·x·c_hub[k,m]`; total = soma; por pacote = total/Σw | `indicador5_perfil_custos` (:95) | custo AC | implementado |
| I6 | `I6 - Benefício AC (%)` | Ganho do MAC sobre o MT | `100·(C_T − C_AC)/C_T` com totais de I5 | `indicador6_beneficio` (:128) | % | implementado |
| I7 | `I7 - Tempo T/AC (s)`, `I7 - Gap T/AC (%)` | Esforço computacional | `runtime` e `gap` de `run_model` | `indicador7_tempo_gap` (:138) | s ; fração (CSV multiplica por 100) | implementado; sem nós explorados |

Erros: `ValueError` se `sum(flow)==0` (I3, I4, I5) ou `C_T==0` (I6). I5 não multiplica por α nem por c de novo e não tem termo "interno" à parte.

## I8, I9 e I10 (implementados na comparação)
Definidos pela planilha "Comparação T-AC" (aba `tabela_alpha_indicadores`). Calculados por `comparar_solucoes` para T e AC, sobre `x_values` completo (inclui x fracionário), e gravados por `tabela_alpha.py`.

| ID | Colunas no CSV (T e AC) | Fórmula (código) | Função | Unidade | Status |
|---|---|---|---|---|---|
| I8 | `I8 - Dois hubs (%)`, `I8 - Um hub (%)`, `I8 - Volume dois hubs` | volume = Σ `flow·x`. Dois hubs: rotas com k≠m. `% = 100·volume_grupo / volume_total`; `Volume dois hubs` = volume com k≠m | `indicadores_de_comparacao.py::indicador8_uso_hubs` (`:183`), sobre `agregar_uso_hubs` (`:149`) | % ; pacotes | implementado |
| I9 | `I9 - Arcos usados`, `I9 - Arco principal`, `I9 - Volume arco principal` | arcos dirigidos k→m (k≠m) com volume > 1e-9; arco de maior volume no formato `"k->m"` (empate: primeiro na ordem das chaves); seu volume. Sem arcos: 0, `None`, 0 | `indicador9_arcos_interhub` (`:205`), sobre `agregar_arcos` (`:162`) | nº; texto; pacotes | implementado |
| I10 | `I10 - Distância inter-hub` | `Σ_{k≠m} flow·x·distance[k,m] / Σ flow·x` (**divide pelo volume total**, não só o inter-hub). NaN se nenhuma rota usa dois hubs | `indicador10_distancia_interhub` (`:218`) | km por pacote | implementado |

**Definição do I10.** Testei três candidatas com a solução de α=0 (p=5, 11 nós) contra a planilha (T 125,0184; AC 106,6957):
| Candidata | T | AC | Reproduz? |
|---|---|---|---|
| (a) média de `distance[k,m]` ponderada pelo volume só das rotas k≠m | 131,449 | 136,642 | não |
| **(b) mesma soma dividida pelo volume total** | **125,0184** | **106,6957** | **sim** |
| (c) média simples das distâncias dos arcos usados | 177,040 | 276,135 | não |
Escolhida a (b). A planilha não traz a fórmula; a escolha reproduz seus valores, mas confirmar com a orientadora que "por pacote" é a leitura desejada.

**Gabarito (α=0, p=5, 11 nós; igual para α=0,1).** I8: T 95,108 % / 4,892 % / 95.107,9747; AC 78,0843 % / 21,9157 % / 78.084,2762. I9: 20 arcos, `1->2`, T 21.150,1527 e AC 31.215,2201. I10: 125,0184 e 106,6957. Conferidos em `tests/test_indicadores_gabarito.py` (percentuais com `abs=5e-4`, porque o gabarito é arredondado: 4,892 contra 4,8920253).

## Análises do app e os indicadores
Desde o passo 3, o app usa as mesmas funções puras (`agregar_uso_hubs`, `agregar_arcos`); a saída dele não mudou (verificado: `repr` idêntico em 12 comparações, MT e MAC, α ∈ {0; 0,5; 1}).
| Função (`app_streamlit.py`) | Indicador | Observação |
|---|---|---|
| `route_hub_usage_analysis` (:228) | **I8** | usa `agregar_uso_hubs` com as rotas de `selected_routes` (x = 1); acrescenta nº de rotas |
| `flow_arc_analysis` (:200) | **I9** (só o tipo inter-hub) | usa `agregar_arcos`; também lista arcos de coleta e entrega |
| `financial_segment_analysis` (:274) | **I5** (mesma decomposição) | calcula a partir de `route_costs` (`selected_routes`), não de `x_values` |
| `route_hub_cost_analysis` (:249) | nenhum | custo por grupo um hub × dois hubs |
Diferença: o app parte de `selected_routes` (uma rota por par, só desenho/resumo); I8–I10 partem de `x_values`. São iguais quando x é inteiro.

## Colunas "Objetivo" e "Status" da planilha
`Objetivo T` e `Objetivo AC` = `objective` (`ObjVal`) do Gurobi de cada modelo (`utils/run_model.py:131`). **Escalas diferentes:** o do MT está em km·pacote e o do MAC em custo AC, então não se comparam. A comparação entre modelos usa I5/I6. `Status T/AC` vem de `tabela_alpha.py::_status` (:27): "Ótimo", "Limite de tempo" ou "Status n".

## C_AC_ST, C_AC_SAC e B_AC (%)
Últimas três colunas do CSV. `C_AC_ST` = `I5 - Custo total T`; `C_AC_SAC` = `I5 - Custo total AC`; `B_AC (%)` = `100·(C_AC_ST − C_AC_SAC)/C_AC_ST`, calculado direto em `tabela_alpha.py::gerar` (igual a `I6` com `rel 1e-9`). C_AC é o **custo total** pela função AC, não o custo de acesso.

## Planilha × CSV gerado
O CSV tem **47 colunas**: as 44 da planilha, na mesma ordem, mais `C_AC_ST`, `C_AC_SAC` e `B_AC (%)` no fim. Linhas: 8 alphas.
