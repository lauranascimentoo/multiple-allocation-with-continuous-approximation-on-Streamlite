# CONTEXTO — MAHLP MT × MAC (cole este arquivo no assistente de IA)

Referência: commit 2a9aa07

Última atualização: 2026-12-06 (passo 2: correções A, B e C)

## Objetivo
Projeto de Iniciação Científica sobre o MAHLP (Multiple Allocation Hub Location Problem, p hubs) no estado de SP.
Compara o modelo **MT** (tradicional, custo por distância) com o **MAC** (custos de coleta/entrega por aproximação contínua, AC).
As duas soluções são avaliadas com a **mesma função de custo AC** e comparadas por indicadores (I1–I7 na comparação; I8–I10 só na planilha/app).

## Módulos
| Arquivo | Responsabilidade |
|---|---|
| `utilidades.py::load_sp_instance` | Lê a instância; monta `flow`, `distance` (haversine), `c_col`, `c_ent`, `c_hub` (com α) |
| `multiple_allocation.py::solve_multiple_allocation_p_hub` | Modelo Gurobi MAC (e núcleo do MT) |
| `multiple_allocation_normal.py::solve_multiple_allocation_normal` | MT: monta custos por distância e chama o solver acima |
| `utils/run_model.py::run_model` | Carrega, resolve, desenha mapa e devolve o dicionário de resultado |
| `utils/indicadores_de_comparacao.py` | Indicadores I1–I7; `executar_comparacao` |
| `utils/tabela_alpha.py` | Tabela de indicadores por α (roda; grade de α e colunas ainda a ajustar) |
| `app_streamlit.py` | Interface (um modelo por vez; aba "Indicadores de comparação") |
| `tests/` | 24 testes pytest (ver `05_testes.md`) |

## Funções objetivo (ambas minimizam)
```
MAC: Σ flow[i,j] · x[i,j,k,m] · ( c_col[i,k] + c_hub[k,m] + c_ent[m,j] )   (multiple_allocation.py:173-181)
MT : mesma expressão, com c_col[i,k]=distance[i,k], c_hub[k,m]=α·distance[k,m], c_ent[m,j]=distance[m,j]
     (multiple_allocation_normal.py:27-41) → unidade km·pacote, sem custo unitário c nem custo interno
```
`x` é CONTINUOUS (relaxada) em [0, 1] (`multiple_allocation.py:135`). `z` é BINARY. Restrições: Σz = p; Σ_km x = 1 por par; Σ_m x[i,j,k,m] ≤ z[k]; Σ_m x[i,j,m,k] ≤ z[k].

## Parâmetros atuais
| Item | Valor | Onde |
|---|---|---|
| Instância principal | `data/SPdata/sp11_intermediarias_instancia_completa.txt` (11 nós, 110 pares) | — |
| Instância grande | `sp53_imediatas_instancia_completa.txt` (53 nós, 2756 pares; sem execução registrada) | — |
| p | 5 (padrão fixo em `utilidades.py:102`) | — |
| α | 0,75 (padrão); testes usam 0,5 | `utilidades.py:25` |
| `c_hub` escalar | 0,0001402 (= ckm_hub/Q_hub = 7,01/50000) | arquivo de instância |
| Q_col = Q_ent | 20100 (escalar global; **lido mas nunca usado: Q não influencia nenhuma conta**; só `c_hub` entra, `utilidades.py:96-100`) | arquivo de instância |
| Q_hub / ckm_hub | 50000 / 7,01 | arquivo de instância |
| gamma, T | 0,01 / 100000 | arquivo de instância |
| `params["c_col"]` (escalar, não usado; a matriz `c_col` é usada) | 1,8 | arquivo de instância |
| `params["c_ent"]` (escalar, não usado; a matriz `c_ent` é usada) | 1,8 | arquivo de instância |
| `beta_col` (lido, não usado) | 5,15 | arquivo de instância |
| `beta_ent` (lido, não usado) | 5,15 | arquivo de instância |

## Indicadores (comparação MT × MAC)
I1 hubs em comum · I2 Jaccard dos hubs · I3 % de demanda realocada e pares alterados · I4 distância média de coleta/entrega (haversine) ·
I5 perfil de custos (coleta, entrega, inter-hub, total, por pacote; regra AC) · I6 benefício % do MAC sobre o MT (usa total de I5) · I7 tempo e gap.
I8 % do fluxo por rotas de 1 × 2 hubs · I9 arcos inter-hub usados, arco principal e volume · I10 distância inter-hub (**não implementado; definição a confirmar, provável: média da distância inter-hub ponderada pelo fluxo**). I8–I10 existem **só no app** (I8, I9) ou não existem (I10), fora da comparação e do CSV.

## Testes
24 testes (16 sem Gurobi + 8 com `@pytest.mark.gurobi`). `pytest -m "not gurobi" -v` ou `pytest -v`. Último resultado (2026-12-06): **24 passed** (16 sem Gurobi). Valores congelados (α=0,5, p=5, 11 nós; parâmetros de 06/12/2026): Teste 1 total 257.404,969173; Teste 2 inter-hub 249,9526124 (α=0,75) e 166,6350750 (α=0,5); Teste 3 `C_AC_SAC` 239.987,5485, `C_AC_ST` 244.386,0082, B_AC 1,7998 %. Regenerar se os parâmetros AC mudarem.

## 5 pendências principais (detalhe em `07_pendencias.md`)
1. `utils/tabela_alpha.py` (já roda) ainda usa `ALPHAS` antigos e o CSV não tem as colunas `C_AC_ST`/`C_AC_SAC`/`B_AC` nem I8–I10.
2. Q não é parametrizável e **nenhum parâmetro AC escalar é usado nas contas** (só `c_hub`); A_i, N_i, demanda municipal e o gerador AC não estão no repositório (submódulo `sp_spatial_gravity_model` vazio).
3. Não há grade p × α × Q, seleção de casos "redes parecidas/diferentes" nem reaproveitamento da solução do MT.
4. VRP/CVRP inexistente.
5. I8–I10 fora da comparação (I10 sem definição); I7 sem `NodeCount`.
Resolvidas no passo 2 (2026-12-06): retornos de erro com 4 valores; x em [0,1] com extração completa (`x > 1e-9`) e validação Σx = 1; `tabela_alpha.py` roda.

## Regra de manutenção
A cada mudança no código: (1) adicionar uma entrada no `CHANGELOG.md`; (2) atualizar o arquivo de `docs/` afetado; (3) atualizar a data e o status dos testes no `CONTEXTO.md`; (4) remover de `07_pendencias.md` o que foi resolvido. Os números de linha citados referem-se ao commit indicado no topo de cada arquivo.
