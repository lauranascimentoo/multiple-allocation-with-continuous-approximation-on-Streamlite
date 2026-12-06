# 04 — Indicadores

Referência: commit 2a9aa07

Todos em `utils/indicadores_de_comparacao.py`, agregados por `comparar_solucoes` (`:148`) e chamados por `executar_comparacao` (`:189`), que valida `ok`, `params`, α e a igualdade de `flow`, `c_col`, `c_ent`, `c_hub_matrix` entre as duas soluções.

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

## I8, I9, I10 — só no app, fora da comparação
Definidos pela planilha "Comparação T-AC" (aba `tabela_alpha_indicadores`). **Nenhum está em `utils/indicadores_de_comparacao.py`, em `comparar_solucoes` ou em `tabela_alpha.py`**; `git log -S"I8 -"` e `-S"Dois hubs T"` (todas as branches) não achou nenhum commit que gerasse essas colunas. A planilha vem de uma versão não versionada do código (e de alphas antigos).

| ID | Colunas na planilha | Definição | Função equivalente no app | Status |
|---|---|---|---|---|
| I8 | `Dois hubs (%)`, `Um hub (%)`, `Volume dois hubs` (T e AC) | Fluxo por rotas com dois hubs distintos (k≠m) × um hub (k=m). **É por volume**, não por nº de pares: `percentual do fluxo = fluxo_grupo / Σ flow` | `app_streamlit.py::route_hub_usage_analysis` (:232-256), campos `fluxo` e `percentual do fluxo` (fração 0–1; a planilha multiplica por 100) | só no app |
| I9 | `Arcos usados`, `Arco principal`, `Volume arco principal` (T e AC) | Nº de arcos **inter-hub dirigidos** (k→m, k≠m) com fluxo, o de maior fluxo e seu volume | `app_streamlit.py::flow_arc_analysis` (:191-229), linha de resumo `tipo = "Inter-hub: hub → hub"`: `numero_arcos`, `maior_fluxo_arco`; o arco é a 1ª linha desse tipo | só no app |
| I10 | `Distância inter-hub` (T e AC) | **Definição a confirmar** (provável: média da distância inter-hub ponderada pelo fluxo) | nenhuma | não implementado |

Conferências:
- I8: na planilha (α=0) 95,108 % + 4,892 % = 100 % e 95.107,97 de ~100.000; compatível com `Σ flow` = 100000 (`T` na instância). A soma de `flow` na instância atual é 100000,000006.
- I9: "20 arcos" = 5·4, o máximo de arcos dirigidos entre 5 hubs. O arco 1→2 com 21.150,1527 é o valor de `flow[(1,2)]` na linha 1 da matriz de fluxo (21150.152672), ou seja, o par (1,2) sozinho usa esse arco no T. `flow_arc_analysis` usa arcos dirigidos (`(start,end)`, :199-203).
- I10: o código não calcula distância inter-hub em nenhum lugar. Candidatas, **não verificáveis**: média das distâncias haversine `distance[k,m]` ponderada pelo fluxo das rotas com k≠m; soma; média simples dos arcos usados. Os valores 125,0184 (T) e 106,6957 (AC) estão na escala de `distance` em km (a partir da região 1, de 112 a 534 km na instância atual), o que sugere média, e não soma. Confirmar com a autora da planilha.
- Nos dois (I8 e I9) o app usa `selected_routes`, que só contém rotas com `x > 0.5`. Com x relaxado e fracionário, o percentual pode não somar 100 % (pendência P1 em `07_pendencias.md`).

## As quatro análises do app e os indicadores
| Função (`app_streamlit.py`) | Indicador | Observação |
|---|---|---|
| `route_hub_usage_analysis` (:232) | **I8** | por volume e também por nº de rotas |
| `flow_arc_analysis` (:191) | **I9** (só o tipo inter-hub) | também lista arcos de coleta e entrega, que nenhum indicador usa |
| `financial_segment_analysis` (:284) | **I5** (mesma decomposição coleta/inter-hub/entrega) | calcula a partir de `route_costs` (`selected_routes`), e não de `x_values`; deve coincidir com I5 quando x é inteiro |
| `route_hub_cost_analysis` (:259) | nenhum | custo por grupo um hub × dois hubs; sem indicador na planilha |

## Colunas "Objetivo" e "Status" da planilha
`Objetivo T` e `Objetivo AC` = `objective` (`ObjVal`) do Gurobi de cada modelo (`utils/run_model.py:131`). **Escalas diferentes:** o do MT está em km·pacote (custo = distância) e o do MAC em custo AC, então não se comparam. A comparação entre modelos usa I5/I6. `Status T/AC` vem de `tabela_alpha.py::_status` (:17-23): "Ótimo", "Limite de tempo" ou "Status n".

## Planilha × CSV gerado hoje
A planilha tem 44 colunas; `tabela_alpha.py` gera 30 (`alpha` até `I7`, mais `Objetivo T/AC` e `Status T/AC`). **Faltam no CSV: todas as colunas de I8, I9 e I10** (14 colunas). Detalhe em `06_experimentos.md`.
