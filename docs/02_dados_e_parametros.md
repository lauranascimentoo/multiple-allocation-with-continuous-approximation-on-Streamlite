# 02 — Dados e parâmetros

Referência: commit 2a9aa07

## Instâncias (`data/SPdata/`)
| Arquivo | Nós | Pares em `flow` | Representa |
|---|---|---|---|
| `sp11_intermediarias_instancia_completa.txt` | 11 | 110 | 11 regiões geográficas intermediárias de SP (IBGE) |
| `sp53_imediatas_instancia_completa.txt` | 53 | 2756 | 53 regiões geográficas imediatas de SP (divisão IBGE de 2017; o 63 é o nº das antigas microrregiões). A lista de municípios de cada região **não é verificável no repositório** |

Ambos: soma de `flow` ≈ 100000 (= `T`). O app lista qualquer arquivo parseável do diretório (`app_streamlit.py:23-35`). Mapas: `data/SPdata/regioes_intermediarias/35xx.geojson` (11 regiões) e `estado_sp.geojson`; usados em `utilidades.py::plot_solution` mesmo para a instância de 53 nós.

## Layout do arquivo (`utilidades.py:25-76`)
`n` · `n` linhas "lat lon" · 7 matrizes n×n, nesta ordem: fluxo, `c_col`, `c_ent`, `d_acesso_col`, `d_acesso_ent`, `d_interno_col`, `d_interno_ent` · 13 linhas "nome valor".

## Parâmetros do arquivo (idênticos nas duas instâncias)
| Nome | Valor | Unidade | Significado | Uso no código |
|---|---|---|---|---|
| `gamma` | 0,01 | — | Parâmetro do modelo gravitacional de demanda (inferido do nome) | só lido/exigido (`utilidades.py:71`) |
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
| `c_hub` | 0,0001402 | R$/pacote·km | = 7,01/50000 | **usado**: `utilidades.py:96-100` |

"Só lido" = `load_sp_instance` exige o nome (`:70-76`) e o guarda em `params`, mas nenhuma conta usa o valor. `d_acesso_*` e `d_interno_*` são devolvidos (`utilidades.py:112-115`) e salvos em `run_model` (`:141-144`); usados só na interface.

## Montagem dos dados (`utilidades.py`)
| Estrutura | Construção | Linha |
|---|---|---|
| `flow[(i,j)]` | matriz lida, só `i≠j` e valor > 0 | 52, 81-85 |
| `distance[(i,j)]` | haversine (raio 6371 km) das coordenadas | 15-22, 95 |
| `c_col[(i,k)]` | `original_c_col[(i,k)]` | 86 |
| `c_ent[(k,j)]` | `original_c_ent[(j,k)]` (transposta: linha j = destino) | 87 |
| `c_hub[(k,m)]` | `0` se k=m, senão `α · params["c_hub"] · distance[(k,m)]` | 96-100 |
| `p` | `override_p` ou 5, limitado a n | 102 |

`c_col` e `c_ent` são **custos completos** (percurso interno incluído); `c_hub` **já contém α**. Consequência: nenhuma função de avaliação pode multiplicar por α ou c de novo.

## Origem dos parâmetros AC
Não verificável no repositório. `A_i` (área IBGE), `N_i` (nº de municípios), demanda municipal (`D_regiao·pop_mun/pop_regiao`), Q e a estimação de `w_ij`, `c_col`, `c_ent` **não aparecem em nenhum `.py`**. O gerador deveria estar em `sp_spatial_gravity_model/`, que é um gitlink (`160000 06aec5f`) sem `.gitmodules` e com diretório vazio. As matrizes são colagens de saída desse gerador.

## Divergências README × instância
| Item | README | Instância atual |
|---|---|---|
| `Q_hub` | 32.000 | 50000 |
| `ckm_hub` | R$ 6,01/km | 7,01 |
| `c_hub` | 0,0001878125 | 0,0001402 |
| α padrão | 0,75 (também no código) | n/a (parâmetro de execução) |
