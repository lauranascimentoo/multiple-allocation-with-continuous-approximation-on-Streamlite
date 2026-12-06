# 03 — Modelos MT e MAC

Referência: commit 2a9aa07

Implementação única: `multiple_allocation.py::_solve_multiple_allocation_p_hub` (linha 9). O MT só troca as matrizes de custo.

## Conjuntos e índices
`nodes` = regiões 1..n; `flow` = pares (i,j) com fluxo > 0 (i≠j); i origem, j destino, k primeiro hub, m segundo hub.

## Variáveis
| Var | Tipo no código | lb/ub | Linha |
|---|---|---|---|
| `z[k]` | `GRB.BINARY` | 0/1 | 79 |
| `x[i,j,k,m]` | `GRB.CONTINUOUS` (relaxada) | **não informados** → padrão Gurobi lb=0, ub=∞ | 97 |

`ub=1` é implícito por Σx=1. O pedido era `lb=0.0, ub=1.0` explícitos. `x` é criada em lotes de 25 pares (`:86-97`).

## Restrições
| Restrição | Expressão | Linha |
|---|---|---|
| `number_of_hubs` | Σ_k z[k] = p | 101 |
| `assign_i_j` | Σ_{k,m} x[i,j,k,m] = 1 | 105-110 |
| `use_first_hub_i_j_k` | Σ_m x[i,j,k,m] ≤ z[k] | 118-121 |
| `use_second_hub_i_j_k` | Σ_m x[i,j,m,k] ≤ z[k] | 122-125 |

## MAC — objetivo (`multiple_allocation.py:129-146`)
```
min Σ_{(i,j),k,m}  flow[i,j] · ( c_col[i,k] + c_hub[k,m] + c_ent[m,j] ) · x[i,j,k,m]
```
Matrizes de `load_sp_instance` (`utils/run_model.py:55-68`). Unidade: custo AC (R$, conforme os parâmetros).

## MT — objetivo (`multiple_allocation_normal.py:27-55`)
Mesma expressão com `c_col[i,k]=distance[i,k]`, `c_hub[k,m]=α·distance[k,m]`, `c_ent[m,j]=distance[m,j]`.
Unidade: **km·pacote**. Não há custo unitário c, custo interno nem `params["c_hub"]`; só α aparece (no termo inter-hub). Há `#/ 1000` comentado (código morto, linhas 28-40). Chamado em `utils/run_model.py:74-82` sem passar as matrizes AC.

## Extração da solução (`multiple_allocation.py:168-187`)
| Saída | Regra | Linha |
|---|---|---|
| `selected_hubs` | `z[k].X > 0.5` | 168 |
| `x_values` | só entradas com `x.X > 0.5` | 172-174 |
| `selected_routes[(i,j)]` | primeira rota (k,m) com `x.X > 0.5` | 176-187 |

Como `x` é relaxada, uma solução com x fracionário (empate) perde o par em `x_values`. Hoje, no teste de 11 nós, todos os 110 pares somam 1.

## Parâmetros do Gurobi e logs
| Item | Valor | Linha |
|---|---|---|
| `time_limit` | 300 s (padrão); descontado do tempo gasto na construção (`remaining_time`) | 19, 55-63, 147 |
| `MIPGap` | só lido (`getattr(model,"MIPGap")`); nenhum alvo configurado | `utils/run_model.py:132` |
| Log do Gurobi | `Logs/gurobi.log` | 75 |
| Log de execução | `Logs/gurobi_execucoes.log` via `write_execution_log` | `utilidades.py:124` |
| Saída gráfica | `outputs/sp_solution_{modelo}.png` | `utils/run_model.py:86` |

`ok` em `run_model` exige `model.Status == GRB.OPTIMAL`, `SolCount > 0` e hubs não vazios (`:125-127`).

## Retornos de falha
Todos os caminhos de `solve_multiple_allocation_p_hub` devolvem 4 valores `(modelo, hubs, rotas, x_values)`: sucesso (`:205`), timeout (`:213`) e as falhas de inicialização (`:72`), de otimização (`:161`) e sem solução (`:166`), que devolvem `(None|mdl, [], {}, {})`. Antes da correção (grupo A) esses três devolviam 3 valores e `run_model` quebrava com "not enough values to unpack". `run_model` marca `ok = False` quando não há solução ótima.
