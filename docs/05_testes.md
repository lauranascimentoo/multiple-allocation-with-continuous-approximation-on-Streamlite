# 05 — Testes

Referência: commit 9bccdac + alterações do passo 4 (ainda não commitadas)

Objetivo: **congelar o comportamento correto** dos cálculos de custo antes de corrigir bugs. Nenhum teste altera código-fonte.

## Como rodar
```bash
pip install pytest          # não está em requirements.txt
pytest -m "not gurobi" -v   # 25 testes, sem solver (licença)
pytest -v                   # 36 testes, com Gurobi
```
`pytest.ini`: `testpaths = tests`; marcador `gurobi`.

**Último resultado (2026-12-06, passo 3, pytest 9.2.0):** 36/36 passaram em 9,9 s; `-m "not gurobi"`: 25 passed, 11 deselected em 0,28 s. Os testes que importam `gurobipy` mas não resolvem (extração de x, retorno de erro de inicialização, indicadores manuais) rodam sem licença.

## Quando e como regenerar os valores fixos
Os números fixos de `test_custo_hub_unico.py` (coleta/entrega/total) valem para os parâmetros da instância em 2026-12-06. Regenerar quando mudarem as matrizes AC (nova instância, Q parametrizado, novos `c_col`/`c_ent`):
1. Rodar o cálculo manual do Teste 1 (`Σ w·(c_col[i,1]+c_hub[1,1]+c_ent[1,j])`) com a instância nova.
2. Conferir que `objetivo_manual` = `perfil["custo_total"]` (o teste de igualdade não tem número fixo e continua valendo).
3. Substituir `COLETA`, `ENTREGA`, `TOTAL` e atualizar o comentário com a data.
Os valores de referência do Teste 3 (hubs, `C_AC_*`, I1–I3) mudam com instância, α, p **e podem variar com a versão do Gurobi**; regenerar rodando `pytest -v` e conferindo com `tabela_alpha`. Os do Teste 2 (249,95 e 166,64) só mudam se `c_hub` escalar, `distance` ou `flow[(1,2)]` mudarem. Os valores de 19/10 (total 187.629,69) estão obsoletos.

## Fixtures — `tests/conftest.py`
| Fixture | Monta |
|---|---|
| `data_11` (session) | `utilidades.load_sp_instance(<raiz>/data/SPdata/sp11_intermediarias_instancia_completa.txt, n_limit=11, override_p=5, alpha=0.5)`, os mesmos argumentos de `run_model` (`utils/run_model.py:35-40`) |
| `data_11_factory(alpha, p=5)` | idem com α/p pedidos, com cache |
Ambas conferem 11 nós e 110 pares. Caminho absoluto com `pathlib`, sem `os.chdir`. O `conftest.py` define `MPLBACKEND=Agg` e `SP_SKIP_PLOT_SHOW=1` e põe a raiz em `sys.path`.

## `tests/test_custo_hub_unico.py` — Teste 1 (sem Gurobi)
Monta: `x = {(i,j,1,1): 1.0}` para todo par de `flow` (todo o fluxo pelo hub 1; p=5, α=0,5, 11 nós). Tolerância: `rel_tol=1e-9, abs_tol=1e-6`.

| Função | Calcula e compara | Esperado | Bug que pega | Gurobi |
|---|---|---|---|---|
| `test_total_igual_objetivo_manual` | `perfil["custo_total"]` = `Σ w·x·(c_col[i,k]+c_hub[k,m]+c_ent[m,j])` | igualdade | indicador usar fórmula diferente do objetivo do MAC (c ou α a mais, termo interno à parte, matriz trocada) | não |
| `test_valores_fixos` | coleta, entrega, inter-hub, total | 128702,484587; 128702,484587; 0; 257404,969173 | mudança silenciosa nas matrizes (ex.: reintrodução do erro de transposição de `c_ent`, `utilidades.py:89`) | não |
| `test_total_e_soma_das_partes` | `total = coleta + entrega + inter_hub` | igualdade | componente fora do total | não |
| `test_custo_por_pacote` | `custo_por_pacote = total / Σ flow` | igualdade | divisor errado (ex.: nº de pares) | não |
| `test_fluxo_zero_levanta_value_error` | `indicador5_perfil_custos` com todos os fluxos 0 | `ValueError` | divisão por zero ou NaN silencioso | não |
| `test_chaves_exatas` | `set(perfil)` | `{custo_coleta, custo_entrega, custo_inter_hub, custo_total, custo_por_pacote}` | volta de `custo_acesso`/`custo_interno` | não |

## `tests/test_custo_dois_hubs.py` — Teste 2 (sem Gurobi)
Monta: par (1,2), rota 1→hub 1→hub 2→2, `x={(1,2,1,2):1.0}`, `flow_par={(1,2): w}`. Fórmula independente da matriz: `inter-hub = w(1,2) · α · params["c_hub"] · distance[(1,2)]`. `rel_tol=1e-9`.

| Função | Calcula e compara | Esperado | Bug que pega | Gurobi |
|---|---|---|---|---|
| `test_inter_hub[0.75]` | α=0,75: inter-hub, coleta = `w·c_col[(1,1)]`, entrega = `w·c_ent[(2,2)]` | 249,9526124 e a fórmula | α omitido ou aplicado 2x na matriz; troca coleta/entrega | não |
| `test_inter_hub[0.5]` | idem, α=0,5 | 166,6350750 | idem | não |
| `test_alpha_uma_unica_vez` | `inter(0,75) / inter(0,5)` | 1,5 | α aplicado duas vezes → razão 2,25 | não |

## `tests/test_consistencia_solver.py` — Teste 3 (`@pytest.mark.gurobi`)
Fixture `resolvido` (escopo `module`): `run_model` para `multiple_normal` e `multiple_ca` (instância de 11 nós, p=5, α=0,5, `time_limit=300`), depois `executar_comparacao(t, ac, alpha=0.5)`. Pula (`importorskip`) se `gurobipy` faltar ou a licença falhar. Notação: `C_AC_ST` e `C_AC_SAC` = `custo_total` do I5 do MT e do MAC; `B_AC = 100·(C_AC_ST−C_AC_SAC)/C_AC_ST`.

| Função | Calcula e compara | Esperado / tolerância | Bug que pega |
|---|---|---|---|
| `test_otimo_gap_zero` | `model_status == OPTIMAL`, `gap` | gap 0 (`abs 1e-9`) | modelo não ótimo contaminando a comparação |
| `test_custo_igual_objetivo_e_ordem` | `C_AC_SAC` vs `ac["objective"]`; `C_AC_SAC ≤ C_AC_ST`; `B_AC` vs I6 | `rel 1e-9, abs 1e-4`; folga `1e-6`; `rel 1e-9` | avaliação diferente do objetivo do solver; MT melhor que o MAC na função que o MAC otimiza |
| `test_soma_x_um_por_par` | Σ_km x por par, nos dois modelos; conjunto de pares = `flow` | 1 ± 1e-6 | filtro `x > 0.5` descartando fluxo fracionário |
| `test_mesmas_matrizes` | `flow`, `c_col`, `c_ent`, `c_hub_matrix` iguais em T e AC | igualdade | avaliação com matrizes diferentes |
| `test_valores_de_referencia` | hubs, `C_AC_SAC`, `C_AC_ST`, B, I1, I2, I3 | hubs MT {1,2,3,5,8}, MAC {1,2,8,9,11}; 239987,5485243802; 244386,0082037; 1,7998 % (`rel 1e-4`); I1=3; I2=0,4286 (`abs 1e-4`); I3=46,60 % (`abs 5e-3`) e 90 pares; `rel 1e-6` | regressão em qualquer modelo/indicador |
| `test_c_col_diferente_levanta_value_error` | `deepcopy` do MAC com um valor de `c_col` alterado | `ValueError` | `executar_comparacao` aceitar soluções com dados diferentes |

**Efeitos colaterais do Teste 3:** `monkeypatch` redireciona `utils.run_model.OUTPUTS_DIR` para um diretório temporário (os PNG não sobrescrevem `outputs/`) e troca `multiple_allocation.write_execution_log` por função vazia (sem `Logs/gurobi_execucoes.log`). **`Logs/gurobi.log` continua sendo escrito** em caminho fixo relativo (`multiple_allocation.py:74-75`), em `Logs/` da raiz (ignorado pelo Git), porque `run_model` faz `os.chdir(ROOT_DIR)`.

**Cuidado ao corrigir o filtro `x > 0.5`:** `test_soma_x_um_por_par` e `test_valores_de_referencia` devem continuar passando.

## `tests/test_retornos_erro.py` — retornos de erro (grupo A)
Verifica que os caminhos de erro devolvem 4 valores e que `run_model` não quebra.
| Função | Monta | Verifica | Bug que pega | Gurobi |
|---|---|---|---|---|
| `test_run_model_nao_quebra_quando_gurobi_nao_inicia` | `gp.Model` trocado por função que levanta `GurobiError`; `run_model` para MT e MAC (11 nós, p=5, α=0,5) | `ok is False`, sem chave `error` (falha tratada, sem "unpack"), `selected_hubs == []`, `x_values == {}` | retorno de 3 valores na linha 110 | não (só o import) |
| `test_erro_na_otimizacao_devolve_4_valores` | modelo real do Gurobi (3 nós) com `optimize()` substituído por `GurobiError` | `len(resultado) == 4` e `resultado[1:] == ([], {}, {})` | linha 202 | sim (cria o modelo) |
| `test_sem_solucao_devolve_4_valores` | idem com `optimize()` vazio (`SolCount = 0`) | idem | linha 207 | sim (cria o modelo) |

## `tests/test_extracao_x.py` — extração de x (grupo B, sem Gurobi)
Testa `multiple_allocation._extrair_solucao(valores_x, flow)`, função pura. Importa `gurobipy` (não precisa de licença).
| Função | Monta | Verifica | Bug que pega |
|---|---|---|---|
| `test_x_fracionario_fica_em_x_values_e_custo_e_media_ponderada` | par (1,2) com x=0,5 em (1,1) e 0,5 em (1,2); `data_11`, α=0,5 | as duas rotas ficam em `x_values`; `custo_total` = `w·(0,5·rota_a + 0,5·rota_b)` (`rel 1e-9, abs 1e-6`) | filtro `x > 0.5` descartando o par (custo 0) |
| `test_selected_routes_escolhe_maior_x` | x=0,3 em (3,3) e 0,7 em (2,2) | `selected_routes[(1,2)] == (2,2)` | rota escolhida pela ordem, não pelo maior x |
| `test_selected_routes_empate_escolhe_primeira_em_ordem_de_chave` | x=0,5 em (3,1) e 0,5 em (2,3) | escolhe (2,3) | desempate arbitrário |
| `test_soma_diferente_de_um_levanta_value_error` | soma 0,5 no par (1,2) | `ValueError` com o par na mensagem | fluxo perdido sem aviso |
| `test_par_sem_nenhuma_rota_levanta_value_error` | par (1,2) sem nenhuma rota | `ValueError` | par ausente aceito |
| `test_valores_minusculos_sao_descartados` | x=1 e x=1e-12 no mesmo par | 1e-12 fora de `x_values`; rota (1,1) | ruído numérico em `x_values` |

## `tests/test_indicadores_i8_i10.py` — I8, I9 e I10 (sem Gurobi)
Soluções manuais de 3 nós (`flow` = {(1,2):10, (2,1):4, (1,3):6}; `distance` = 100·|a−b|). Tolerância `rel=1e-9, abs=1e-9`.
| Função | Monta | Verifica | Bug que pega |
|---|---|---|---|
| `test_um_hub_i8_zero_e_cem_por_cento` | todo fluxo pelo hub 1 | I8: 0 % dois hubs, 100 % um hub, volume 0 | k=m contado como inter-hub |
| `test_um_hub_sem_arcos_e_i10_nan` | idem | 0 arcos, principal `None`, volume 0; I10 = NaN | divisão por zero ou 0 em vez de NaN |
| `test_uma_rota_1_para_2` | par (1,2) por hub 1→2 | I8 50 %/50 %, volume 10; I9 = 1 arco, `"1->2"`, 10; I10 = 10·100/20 = 50 | denominador errado (volume inter-hub em vez do total) |
| `test_x_fracionario_divide_o_volume` | x = 0,5/0,5 | volume dois hubs = 5; arco principal 5 | ignorar x fracionário |
| `test_arco_principal_empate_escolhe_a_primeira_chave` | dois arcos com volume 5 | `"1->2"` | desempate não determinístico |
| `test_volume_zero_levanta_value_error` | `flow` 0 | `ValueError` (I8 e I10) | divisão por zero |
| `test_agregar_arcos_ignora_trechos_com_inicio_igual_ao_fim` | rota (1,2,1,1) | só a entrega 1→2 com 10 | arcos de uma região para ela mesma |

## `tests/test_indicadores_gabarito.py` — gabarito da planilha (`@pytest.mark.gurobi`)
Resolve MT e MAC com α=0, p=5, 11 nós e compara I8, I9, I10 com a planilha. Percentuais `abs=5e-4` (o gabarito é arredondado: 4,892 contra 4,8920253); volumes, distâncias `rel=1e-6`; arcos e arco principal exatos. Pega: mudança de definição do I10 ou erro de volume. **Regenerar** os valores se os parâmetros AC mudarem.

## `tests/test_tabela_alpha.py` — formato da tabela
| Função | Verifica | Gurobi |
|---|---|---|
| `test_alphas_crescentes_e_incluem_os_antigos` | `ALPHAS` ordenado, igual a [0, 0.1, 0.2, 0.3, 0.5, 0.75, 0.8, 1] e contendo os antigos | não |
| `test_escrever_csv_formato_excel` | BOM UTF-8, `;`, vírgula decimal, NaN vazio | não |
| `test_colunas_ordem_e_b_ac_igual_i6` | I8–I10 entre `I7 - Gap AC (%)` e `Objetivo T`; 7 colunas finais; `C_AC_ST`/`C_AC_SAC` = I5; `B_AC (%)` = I6 (`rel 1e-9`, antes de arredondar) e = fórmula direta | sim |

## Não coberto
`utils/tabela_alpha.py`, o app Streamlit, I4/I7 isolados, a instância de 53 nós, `test.py` (script manual com instâncias CAB; não é pytest), regressão da transposição de `c_ent` além do valor fixo do Teste 1.
