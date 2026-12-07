# 03 — Modelos MT e MAC

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

Implementação única: `multiple_allocation.py::_solve_multiple_allocation_p_hub` (linha 47). O MT só troca as matrizes de custo.

## Conjuntos e índices
`nodes` = regiões 1..n; `flow` = pares (i,j) com fluxo > 0 (i≠j); i origem, j destino, k primeiro hub, m segundo hub.

## Variáveis
| Var | Tipo no código | lb/ub | Linha |
|---|---|---|---|
| `z[k]` | `GRB.BINARY` | 0/1 | 117 |
| `x[i,j,k,m]` | `GRB.CONTINUOUS` (relaxada) | `lb=0.0`, `ub=1.0` | 136 |

`x` é criada em lotes de 25 pares (`:124-136`).

## Restrições
| Restrição | Expressão | Linha |
|---|---|---|
| `number_of_hubs` | Σ_k z[k] = p | 140 |
| `assign_i_j` | Σ_{k,m} x[i,j,k,m] = 1 | 144-149 |
| `use_first_hub_i_j_k` | Σ_m x[i,j,k,m] ≤ z[k] | 157-160 |
| `use_second_hub_i_j_k` | Σ_m x[i,j,m,k] ≤ z[k] | 161-164 |

## MAC — objetivo (`multiple_allocation.py:168-185`)
```
min Σ_{(i,j),k,m}  flow[i,j] · ( c_col[i,k] + c_hub[k,m] + c_ent[m,j] ) · x[i,j,k,m]
```
Matrizes de `load_sp_instance` (`utils/run_model.py:55-68`). Unidade: custo AC (R$, conforme os parâmetros).

## MT — objetivo (`multiple_allocation_normal.py:28-56`)
Mesma expressão com `c_col[i,k]=distance[i,k]`, `c_hub[k,m]=α·distance[k,m]`, `c_ent[m,j]=distance[m,j]`.
Unidade: **km·pacote**. Não há custo unitário c, custo interno nem `params["c_hub"]`; só α aparece (no termo inter-hub). Há `#/ 1000` comentado (código morto, linhas 29-41). Chamado em `utils/run_model.py:74-82` sem passar as matrizes AC.

## Extração da solução (`multiple_allocation.py:10-44` e `:209-213`)
`x` é criada com `lb=0.0, ub=1.0` (`vtype=GRB.CONTINUOUS`). Depois da otimização com `SolCount > 0` (ótimo ou viável), `_extrair_solucao(valores_x, flow)` monta a saída. Função pura, testável sem Gurobi (`tests/test_extracao_x.py`).
| Saída | Regra |
|---|---|
| `selected_hubs` | `z[k].X > 0.5` |
| `x_values` | todas as entradas com `x > X_MINIMO` (1e-9). Pode haver várias rotas fracionárias por par |
| validação | para cada par de `flow`, Σx = 1 (tolerância `TOL_SOMA_X` = 1e-6); senão `ValueError` com o par e a soma. `run_model` captura e devolve `ok = False` com `error` |
| `selected_routes[(i,j)]` | rota (k,m) de maior x; no empate, a primeira em ordem de chave. **Só para desenho e resumo**; custos e indicadores usam `x_values` completo |

## Parâmetros do Gurobi e logs
| Item | Valor | Linha |
|---|---|---|
| `time_limit` | `TIME_LIMIT_PADRAO` = 300 s (`configs/parametros.py`); descontado do tempo gasto na construção (`remaining_time`) | 57, 93-101, 186 |
| `MIPGap` | lido (`getattr(model,"MIPGap")`); alvo só se `MIP_GAP_PADRAO` não for `None` (hoje `None`: padrão do Gurobi, 1e-4; `multiple_allocation.py:187-188`) | `utils/run_model.py:132` |
| Log do Gurobi | `Logs/gurobi.log` | 113 |
| Log de execução | `Logs/gurobi_execucoes.log` via `write_execution_log` | `utilidades.py:126` |
| Saída gráfica | `outputs/sp_solution_{modelo}.png` | `utils/run_model.py:86` |

`ok` em `run_model` exige `model.Status == GRB.OPTIMAL`, `SolCount > 0` e hubs não vazios (`:125-127`).

## Retornos de falha
Todos os caminhos de `solve_multiple_allocation_p_hub` devolvem 4 valores `(modelo, hubs, rotas, x_values)`: sucesso (`:231`), timeout (`:239`) e as falhas de inicialização (`:110`), de otimização (`:202`) e sem solução (`:207`), que devolvem `(None|mdl, [], {}, {})`. Antes da correção (grupo A) esses três devolviam 3 valores e `run_model` quebrava com "not enough values to unpack". `run_model` marca `ok = False` quando não há solução ótima.
