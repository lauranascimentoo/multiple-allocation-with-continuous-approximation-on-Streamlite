# CONTEXTO — MAHLP MT × MAC (cole este arquivo no assistente de IA)

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

Última atualização: 2026-12-07 (passo 4: configuração centralizada)

## Objetivo
Projeto de Iniciação Científica sobre o MAHLP (Multiple Allocation Hub Location Problem, p hubs) no estado de SP.
Compara o modelo **MT** (tradicional, custo por distância) com o **MAC** (custos de coleta/entrega por aproximação contínua, AC).
As duas soluções são avaliadas com a **mesma função de custo AC** e comparadas por indicadores I1–I10 (todos na comparação e no CSV).

## Módulos
| Arquivo | Responsabilidade |
|---|---|
| `utilidades.py::load_sp_instance` | Lê a instância; monta `flow`, `distance` (haversine), `c_col`, `c_ent`, `c_hub` (com α) |
| `multiple_allocation.py::solve_multiple_allocation_p_hub` | Modelo Gurobi MAC (e núcleo do MT) |
| `multiple_allocation_normal.py::solve_multiple_allocation_normal` | MT: monta custos por distância e chama o solver acima |
| `utils/run_model.py::run_model` | Carrega, resolve, desenha mapa e devolve o dicionário de resultado |
| `utils/indicadores_de_comparacao.py` | Indicadores I1–I10; `executar_comparacao` |
| `utils/tabela_alpha.py` | Tabela de indicadores por α no formato da planilha (47 colunas, 8 α); `python -m utils.tabela_alpha` |
| `app_streamlit.py` | Interface (um modelo por vez; aba "Indicadores de comparação") |
| `tests/` | 36 testes pytest (ver `05_testes.md`) |

## Funções objetivo (ambas minimizam)
```
MAC: Σ flow[i,j] · x[i,j,k,m] · ( c_col[i,k] + c_hub[k,m] + c_ent[m,j] )   (multiple_allocation.py:174-182)
MT : mesma expressão, com c_col[i,k]=distance[i,k], c_hub[k,m]=α·distance[k,m], c_ent[m,j]=distance[m,j]
     (multiple_allocation_normal.py:28-42) → unidade km·pacote, sem custo unitário c nem custo interno
```
`x` é CONTINUOUS (relaxada) em [0, 1] (`multiple_allocation.py:136`). `z` é BINARY. Restrições: Σz = p; Σ_km x = 1 por par; Σ_m x[i,j,k,m] ≤ z[k]; Σ_m x[i,j,m,k] ≤ z[k].

## Parâmetros atuais
Valores padrão (p, α, `time_limit`, instâncias, Q_BASE, grade) ficam em **`configs/parametros.py`**; caminhos de pastas em `configs/paths.py`. `time_limit` = `TIME_LIMIT_PADRAO` = 300 s; `MIP_GAP_PADRAO = None` (padrão do Gurobi).
| Item | Valor | Onde |
|---|---|---|
| Instância principal | `INSTANCIA_PADRAO` = `data/SPdata/sp11_intermediarias_instancia_completa.txt` (11 nós, 110 pares) | `configs/parametros.py` |
| Instância grande | `INSTANCIA_53` = `sp53_imediatas_instancia_completa.txt` (53 nós, 2756 pares; sem execução registrada) | `configs/parametros.py` |
| p | `P_PADRAO` = 5 | `configs/parametros.py` |
| α | `ALPHA_PADRAO` = 0,75 (testes usam 0,5 e 0,75, fixos nos testes) | `configs/parametros.py` |
| `c_hub` escalar | 0,0001402 (= ckm_hub/Q_hub = 7,01/50000) | arquivo de instância |
| Q_col = Q_ent | 20100 (escalar global; **lido mas nunca usado: Q não influencia nenhuma conta**; só `c_hub` entra, `utilidades.py:98-102`) | arquivo de instância |
| Q_hub / ckm_hub | 50000 / 7,01 | arquivo de instância |
| gamma, T | 0,01 / 100000 | arquivo de instância |
| `params["c_col"]` (escalar, não usado; a matriz `c_col` é usada) | 1,8 | arquivo de instância |
| `params["c_ent"]` (escalar, não usado; a matriz `c_ent` é usada) | 1,8 | arquivo de instância |
| `beta_col` (lido, não usado) | 5,15 | arquivo de instância |
| `beta_ent` (lido, não usado) | 5,15 | arquivo de instância |

## Indicadores (comparação MT × MAC, `utils/indicadores_de_comparacao.py`)
I1 hubs em comum · I2 Jaccard dos hubs · I3 % de demanda realocada e pares alterados · I4 distância média de coleta/entrega (haversine) ·
I5 perfil de custos (coleta, entrega, inter-hub, total, por pacote; regra AC) · I6 benefício % do MAC sobre o MT (usa total de I5) · I7 tempo e gap ·
I8 % do volume por rotas de dois hubs / um hub e volume com dois hubs · I9 arcos inter-hub usados, arco principal e seu volume · I10 distância inter-hub por pacote (`Σ_{k≠m} w·x·d(k,m) / Σ w·x`; reproduz a planilha). `C_AC_ST`, `C_AC_SAC` e `B_AC (%)` = custo total AC de MT e MAC e benefício (não é custo de acesso).

## Testes
36 testes (25 sem Gurobi + 11 com `@pytest.mark.gurobi`). `pytest -m "not gurobi" -v` ou `pytest -v`. Último resultado (2026-12-06): **36 passed** (25 sem Gurobi). Valores congelados (α=0,5, p=5, 11 nós; parâmetros de 06/12/2026): Teste 1 total 257.404,969173; Teste 2 inter-hub 249,9526124 (α=0,75) e 166,6350750 (α=0,5); Teste 3 `C_AC_SAC` 239.987,5485, `C_AC_ST` 244.386,0082, B_AC 1,7998 %. Regenerar se os parâmetros AC mudarem.

## 5 pendências principais (detalhe em `07_pendencias.md`)
1. Duas versões da instância/leitura de `c_ent` já usadas (antiga Q=650, atual Q=20100); qual segue as instruções de 10/11 não é verificável. Q é escalar fixo (`Q_BASE = None`); o gerador AC (`sp_spatial_gravity_model`) entrou no repositório em `9bccdac` e ainda não foi analisado; nenhum parâmetro AC escalar é usado nas contas.
2. `c_ent` é a mesma matriz que `c_col` (coleta = entrega nas tabelas); confirmar se é intencional.
3. MT em α=1 tem soluções ótimas múltiplas: o custo AC da solução do MT varia com `Seed`; propor critério de desempate/`Seed`/`Threads` fixos. `MIPGap` padrão 1e-4.
4. Não há grade p × α × Q, seleção de casos "redes parecidas/diferentes", nem VRP/CVRP.
5. I7 sem `NodeCount`; app sem MT e MAC lado a lado e sem seletor de Q; instância de 53 nós sem execução registrada.
Resolvidas no passo 4: p, α, `time_limit` e instância padrão em `configs/parametros.py` (sem mudança de comportamento). Resolvidas no passo 2: retornos de erro com 4 valores; x em [0,1] com extração completa e Σx = 1; `tabela_alpha.py` roda. No passo 3: α {0,2; 0,8} e `C_AC_*`/`B_AC`; I8–I10; cópia datada do CSV. Conferência final (2026-12-06): tabela confere com a planilha em α = 0; 0,3; 0,5; 0,75.

## Regra de manutenção
A cada mudança no código: (1) adicionar uma entrada no `CHANGELOG.md`; (2) atualizar o arquivo de `docs/` afetado; (3) atualizar a data e o status dos testes no `CONTEXTO.md`; (4) remover de `07_pendencias.md` o que foi resolvido. Os números de linha citados referem-se ao commit indicado no topo de cada arquivo.
