# 02 — Dados e parâmetros

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

## Instâncias (`data/SPdata/`)
| Arquivo | Nós | Pares em `flow` | Representa |
|---|---|---|---|
| `sp11_intermediarias_instancia_completa.txt` | 11 | 110 | 11 regiões geográficas intermediárias de SP (IBGE) |
| `sp53_imediatas_instancia_completa.txt` | 53 | 2756 | 53 regiões geográficas imediatas de SP (divisão IBGE de 2017; o 63 é o nº das antigas microrregiões). A lista de municípios de cada região **não é verificável no repositório** |

Ambos: soma de `flow` ≈ 100000 (= `T`). O app lista qualquer arquivo parseável do diretório (`app_streamlit.py:24-36`). Mapas: `data/SPdata/regioes_intermediarias/35xx.geojson` (11 regiões) e `estado_sp.geojson`; usados em `utilidades.py::plot_solution` mesmo para a instância de 53 nós.

## Valores padrão (`configs/parametros.py`)
Fonte única dos padrões (passo 4): `P_PADRAO = 5`, `ALPHA_PADRAO = 0.75`, `TIME_LIMIT_PADRAO = 300` s, `MIP_GAP_PADRAO = None` (padrão do Gurobi, 1e-4), `INSTANCIA_11`, `INSTANCIA_53`, `INSTANCIA_PADRAO = INSTANCIA_11`, `Q_BASE = None` (a definir), `GRADE_P`, `GRADE_ALPHA`, `GRADE_Q_FATORES`. Usados por `utilidades.py`, `app_streamlit.py`, `multiple_allocation*.py`, `single_allocation.py`, `utils/tabela_alpha.py` e `tests/conftest.py`. `GRADE_P`, `GRADE_Q_FATORES` e `Q_BASE` ainda não têm uso. Os α dos testes (0,5 e 0,75) continuam fixos nos testes, de propósito.

## Layout do arquivo (`utilidades.py:27-78`)
`n` · `n` linhas "lat lon" · 7 matrizes n×n, nesta ordem: fluxo, `c_col`, `c_ent`, `d_acesso_col`, `d_acesso_ent`, `d_interno_col`, `d_interno_ent` · 13 linhas "nome valor".

## Parâmetros do arquivo (idênticos nas duas instâncias)
| Nome | Valor | Unidade | Significado | Uso no código |
|---|---|---|---|---|
| `gamma` | 0,01 | — | Parâmetro do modelo gravitacional de demanda (inferido do nome) | só lido/exigido (`utilidades.py:73`) |
| `T` | 100000 | pacotes | Demanda total (soma de `flow`) | só lido |
| `rho_col` | 0 | — | Não verificável (gerador ausente) | só lido |
| `rho_ent` | 0 | — | Não verificável (gerador ausente) | só lido |
| `Q_col` | 20100 | pacotes | Capacidade de coleta usada na AC | só lido (nenhuma fórmula usa Q) |
| `Q_ent` | 20100 | pacotes | Capacidade de entrega usada na AC | só lido (nenhuma fórmula usa Q) |
| `beta_col` | 5,15 | — | Não verificável | só lido |
| `beta_ent` | 5,15 | — | Não verificável | só lido |
| `params["c_col"]` (**escalar**; não é a matriz `c_col[(i,k)]`) | 1,8 | custo/km (inferido) | Custo unitário da AC | só lido |
| `params["c_ent"]` (**escalar**; não é a matriz `c_ent[(m,j)]`) | 1,8 | custo/km (inferido) | Custo unitário da AC | só lido |
| `Q_hub` | 50000 | pacotes | Capacidade do caminhão inter-hub | só lido |
| `ckm_hub` | 7,01 | R$/km | Custo do caminhão por km | só lido |
| `c_hub` | 0,0001402 | R$/pacote·km | = 7,01/50000 | **usado**: `utilidades.py:98-102` |

"Só lido" = `load_sp_instance` exige o nome (`:72-78`) e o guarda em `params`, mas nenhuma conta usa o valor. `d_acesso_*` e `d_interno_*` são devolvidos (`utilidades.py:114-117`) e salvos em `run_model` (`:141-144`); usados só na interface.

## Montagem dos dados (`utilidades.py`)
| Estrutura | Construção | Linha |
|---|---|---|
| `flow[(i,j)]` | matriz lida, só `i≠j` e valor > 0 | 54, 83-87 |
| `distance[(i,j)]` | haversine (raio 6371 km) das coordenadas | 17-24, 97 |
| `c_col[(i,k)]` | `original_c_col[(i,k)]` | 88 |
| `c_ent[(k,j)]` | `original_c_ent[(j,k)]` (transposta: linha j = destino) | 89 |
| `c_hub[(k,m)]` | `0` se k=m, senão `α · params["c_hub"] · distance[(k,m)]` | 98-102 |
| `p` | `override_p` ou `P_PADRAO` (5), limitado a n | 104 |

`c_col` e `c_ent` são **custos completos** (percurso interno incluído); `c_hub` **já contém α**. Consequência: nenhuma função de avaliação pode multiplicar por α ou c de novo.

## `c_ent` e `c_col` no arquivo
As duas matrizes lidas do arquivo são **idênticas** (e também `d_acesso_*`, `d_interno_*` e os parâmetros `_col`/`_ent`). `c_ent[(k,j)] = original_c_ent[(j,k)]` (`utilidades.py:89`) faz `c_ent[(m,j)] = c_col[(j,m)]`: o custo de entregar em j a partir do hub m é o de coletar em j para o hub m. Com `flow` simétrico, coleta e entrega totais coincidem quando as rotas são simétricas.
Versões já usadas: o arquivo antigo `sp11_instancia_ordenada.txt` (`rho=2`, `Q=650`, `beta=1.15`, `Q_hub=32000`, `ckm_hub=6,01`; coleta via hub 1 = 98.463,40) e o atual. Em 19/10 a leitura de `c_ent` não transpunha (entrega via hub 1 = 89.166,30, total 187.629,69); com o arquivo antigo e a leitura atual o total seria 196.926,79.

## Origem dos parâmetros AC
Não verificável no repositório. `A_i` (área IBGE), `N_i` (nº de municípios), demanda municipal (`D_regiao·pop_mun/pop_regiao`), Q e a estimação de `w_ij`, `c_col`, `c_ent` **não aparecem em nenhum `.py`**. O gerador deveria estar em `sp_spatial_gravity_model/`, que é um gitlink (`160000 06aec5f`) sem `.gitmodules` e com diretório vazio. As matrizes são colagens de saída desse gerador.

## Divergências README × instância
| Item | README | Instância atual |
|---|---|---|
| `Q_hub` | 32.000 | 50000 |
| `ckm_hub` | R$ 6,01/km | 7,01 |
| `c_hub` | 0,0001878125 | 0,0001402 |
| α padrão | 0,75 (também no código) | n/a (parâmetro de execução) |
