# 01 — Visão geral

Referência: commit b335f6b + alterações do passo 3 (ainda não commitadas)

## O que é
MAHLP: escolher exatamente `p` hubs e, para cada par origem-destino (i,j), uma rota `i → k → m → j` (k, m hubs; k = m permitido) minimizando o custo total. Alocação múltipla: pares com a mesma origem podem usar hubs diferentes.

| | MT | MAC |
|---|---|---|
| Arquivo | `multiple_allocation_normal.py` | `multiple_allocation.py` |
| Custo coleta `c_col[i,k]` | `distance[i,k]` | matriz AC da instância (inclui percurso interno) |
| Custo inter-hub `c_hub[k,m]` | `α·distance[k,m]` | `α·params["c_hub"]·distance[k,m]` (0 se k=m) |
| Custo entrega `c_ent[m,j]` | `distance[m,j]` | matriz AC da instância (inclui percurso interno) |
| Unidade do objetivo | km·pacote | custo AC |

O MT chama o mesmo solver do MAC (`multiple_allocation_normal.py:43-55`), então variáveis e restrições são idênticas.

## Fluxo de execução
```mermaid
flowchart LR
  A[arquivo de instância] --> B[utilidades.load_sp_instance]
  B --> C[run_model]
  C --> D[solver Gurobi<br/>MT ou MAC]
  D --> C
  C --> E[dict de resultado<br/>x_values, c_col, c_ent, c_hub_matrix, flow...]
  E --> F[executar_comparacao]
  F --> G[indicadores I1-I7]
  G --> H[CSV via tabela_alpha.py]
  G --> I[Streamlit]
```
`run_model` (`utils/run_model.py:17`) faz `os.chdir(ROOT_DIR)` (linha 34) e carrega a instância (35-40). MT e MAC devolvem as **matrizes AC** no resultado (linhas 145-147), mesmo o MT, para a avaliação comum.

## Instalar e rodar
- Python 3.10+ (testado em 3.14), Gurobi com licença válida (testado com gurobipy 13.0.3).
- `pip install -r requirements.txt` (streamlit, matplotlib, gurobipy). Para testes: `pip install pytest` (**não está em `requirements.txt`**).
- App: `streamlit run app_streamlit.py`.
- Testes: `pytest -m "not gurobi" -v` (sem solver) ou `pytest -v`.
- Tabela por α: `python -m utils.tabela_alpha` (**hoje falha**, ver `07_pendencias.md`).
- Instância de 11 nós resolve em ~0,1 s; a de 53 tem ~7,7 milhões de variáveis x estimadas (2756·53²) e não há execução registrada.
