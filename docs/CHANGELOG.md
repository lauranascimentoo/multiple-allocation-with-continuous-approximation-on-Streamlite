# CHANGELOG

Referência: commit 71bcb2e

Entradas mais recentes primeiro. Datas = data do commit (`git log`). "Testes": até 2026-12-05 não havia testes automatizados.

## 2026-12-06 — Referência dos docs atualizada para `71bcb2e`
**O que mudou:** a linha `Referência: commit …` dos `docs/` passa a apontar para `71bcb2e` (código dos grupos A–C). Números de linha de `multiple_allocation.py` e `tabela_alpha.py` conferidos nesse commit; os demais arquivos-fonte não mudaram desde `2a9aa07`.
**Por quê:** o hash do commit só existe depois de commitar, então a referência entra num commit de documentação à parte.
**Arquivos:** `docs/*.md`. **Testes:** 24 passed (sem mudança de código).

## 2026-12-06 — Grupo C: `tabela_alpha.py` roda
**O que mudou:** `INSTANCE` aponta para `sp11_intermediarias_instancia_completa.txt`; gap `None` vira NaN em vez de quebrar com `100 * None` (`_gap_percentual`); CSVs antigos de 20/10 movidos de `outputs/` para `outputs/antigos/` (não apagados). `ALPHAS`, nomes de colunas e formato do CSV **não** foram alterados.
**Por quê:** pendência 4 da auditoria (o script apontava para um arquivo inexistente).
**Arquivos:** `utils/tabela_alpha.py`, `outputs/antigos/` (ignorado pelo Git), `docs/`.
**Testes:** `pytest -m "not gurobi"`: 16 passed, 8 deselected; `pytest -v`: 24 passed. O script terminou com código 0; linha α=0,5: custo total T 244.386,0082; AC 239.987,5485; benefício 1,7998 %. Nenhum x fracionário em α ∈ {0; 0,1; 0,3; 0,5; 0,75; 1}, MT e MAC.

## 2026-12-06 — Grupo B: relaxação de x
**O que mudou:** `x` com `lb=0.0, ub=1.0`; `x_values` guarda `x > 1e-9` (antes `> 0.5`); nova função `_extrair_solucao` valida Σx = 1 por par (`ValueError`) e escolhe `selected_routes` pela rota de maior x (empate: primeira em ordem de chave); novo `tests/test_extracao_x.py` (6 testes).
**Por quê:** pendências 1 e 2 da auditoria: com x relaxado, um par com x fracionário sumia de `x_values` e I3/I4/I5 subestimavam o custo sem aviso. Pedido da orientadora de 28/10 (`lb`/`ub`).
**Arquivos:** `multiple_allocation.py`, `tests/test_extracao_x.py`, `docs/`.
**Testes:** `pytest -m "not gurobi"`: 16 passed, 8 deselected; `pytest -v`: 24 passed (inclui o Teste 3 com os valores de referência inalterados).

## 2026-12-06 — Grupo A: retornos de erro com 4 valores
**O que mudou:** `multiple_allocation.py:72,161,166` passam a devolver `(modelo, [], {}, {})`, igual ao retorno normal; novo `tests/test_retornos_erro.py` (3 testes).
**Por quê:** pendência 3 da auditoria: com 3 valores, `run_model` quebrava no desempacotamento e mascarava a falha real. Base: `6fd6236`.
**Arquivos:** `multiple_allocation.py`, `tests/test_retornos_erro.py`, `docs/`.
**Testes:** `pytest -m "not gurobi"`: 10 passed, 8 deselected; `pytest -v`: 18 passed. Os 3 testes novos falham sem a correção.

## 2026-12-06 — Conferência final de testes e documentação
**O que mudou:** `pytest==9.2.0` em `requirements.txt`; aviso de data/regeneração no Teste 3; correções em `docs/`: 63 era o nº de microrregiões e as regiões imediatas de SP são 53; distinção entre os **escalares** `params["c_col"]`/`params["c_ent"]` (não usados) e as **matrizes** `c_col`/`c_ent` (usadas); I10 marcado "não implementado, definição a confirmar".
**Por quê:** revisão pedida antes do commit. Citações `arquivo:linha` e nomes de funções conferidos no commit `2a9aa07`.
**Arquivos:** `docs/`, `tests/test_consistencia_solver.py`, `requirements.txt`, `README.md`.
**Testes:** 15/15 em 4,5 s; sem Gurobi, 9/9 em 0,29 s.
**Commit:** `Adiciona testes automatizados e documentação técnica (base 2a9aa07)`. Documentação conferida; o hash do commit não pode constar dentro do próprio commit: consultar `git log -1 --format=%h -- docs/CHANGELOG.md`.

## 2026-12-06 — Documentação técnica
**O que mudou:** criados `docs/*.md`; `README.md` ganhou a seção "Documentação" e teve `Q_hub`, `ckm_hub` e `c_hub` corrigidos para a instância atual (α padrão 0,75 já coincidia com o código).
**Por quê:** registrar o que o código faz, o que cada teste verifica e o que está pendente, para a equipe e para uso como contexto de IA. Commit-base: `2a9aa07`.
**Arquivos:** `docs/`, `README.md`.
**Testes:** 15/15 passaram (sem Gurobi: 9/9).

## 2026-12-06 — Criação dos testes automatizados
**O que mudou:** `tests/` (`conftest.py`, `test_custo_hub_unico.py`, `test_custo_dois_hubs.py`, `test_consistencia_solver.py`) e `pytest.ini`.
**Por quê:** congelar o cálculo de custo (I5/I6) antes das correções de bugs.
**Arquivos:** `pytest.ini`, `tests/*`.
**Testes:** 15 passed em 3,6 s; sem Gurobi, 9 passed em 0,09 s.

## 2026-11-24 — `2a9aa07` — Leitura de `c_ent`
**O que mudou:** `c_ent[(k,j)] = original_c_ent[(j,k)]` (linha j, não coluna k).
**Por quê:** a linha da matriz de entrega indexa o destino.
**Arquivos:** `utilidades.py`. **Testes:** sem testes à época.

## 2026-11-16 — `ba70111`, `146d027` — Nova instância e tabela completa
**O que mudou:** novo arquivo de instância considerando a área total das regiões; `tabela_alpha.py` inclui todos os indicadores (I1–I7).
**Por quê:** parâmetros AC de 10/11 (área total das regiões). **Arquivos:** `data/SPdata/*`, `utils/tabela_alpha.py`. **Testes:** sem testes à época.

## 2026-11-01 — `dbb7f1a` — Relaxação de x
**O que mudou:** `vtype=GRB.CONTINUOUS` nas variáveis `x`.
**Por quê:** desempenho (pedido da orientadora de 28/10). `lb=0.0, ub=1.0` explícitos não foram adicionados e o filtro `x > 0.5` ficou (pendências 1 e 2).
**Arquivos:** `multiple_allocation.py`. **Testes:** sem testes à época.

## 2026-10-28 — `2332164` — Indicador 7
**O que mudou:** tempo e gap. **Arquivos:** `utils/indicadores_de_comparacao.py`, `app_streamlit.py`. **Testes:** sem testes à época.

## 2026-10-27 — `740cc63` — Instância de 53 regiões
**O que mudou:** `sp53_imediatas_instancia_completa.txt` (nome atual). **Observação:** composição dos 53 nós não verificável no repositório. **Testes:** sem testes à época.

## 2026-10-21 — `e945856` — Tabela de indicadores por α
**O que mudou:** primeira versão de `utils/tabela_alpha.py`. **Testes:** sem testes à época.

## 2026-10-20 — `088d7b4` — Avaliação com as matrizes do MAC (pedido de 19/10)
**O que mudou:** `indicador5_perfil_custos(x_values, flow, c_col, c_ent, c_hub_matrix)`; `comparar_solucoes` e `executar_comparacao` passam a usar as mesmas matrizes AC nas duas soluções; `run_model` devolve `c_col`, `c_ent`, `c_hub_matrix`; colunas do Streamlit viram `custo coleta` e `custo entrega`.
**Por quê:** pedido da orientadora de 19/10: avaliar S_T e S_AC pela mesma regra de custo, sem multiplicar α/c de novo e sem `custo_acesso`/`custo_interno`.
**Arquivos:** `app_streamlit.py`, `utils/indicadores_de_comparacao.py`, `utils/run_model.py`. **Testes:** sem testes à época.

## 2026-10-19 — `ad14a32` — `test.py`
**O que mudou:** script manual do MT em instâncias CAB (não é pytest).

## 2026-10-14 — `60f226c`, `78a27b7`
**O que mudou:** retirado o α que multiplicava pela segunda vez no MAC (`multiple_allocation.py`); corrigido o cache da comparação no app.
