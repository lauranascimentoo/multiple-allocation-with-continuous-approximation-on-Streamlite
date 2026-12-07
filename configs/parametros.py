"""Valores padrão do projeto: p, alpha, time_limit, instâncias, Q e grade de experimentos.

Fonte única dos padrões usados por utilidades.py, app_streamlit.py,
multiple_allocation*.py, single_allocation.py, utils/tabela_alpha.py e tests/conftest.py.
Caminhos de pastas ficam em configs/paths.py.
"""

# --- Valores padrão do modelo ---
P_PADRAO = 5                     # número de hubs (limitado ao número de nós da instância)
ALPHA_PADRAO = 0.75              # fator de desconto inter-hub, usado por MT e MAC
TIME_LIMIT_PADRAO = 300          # segundos, limite total do Gurobi
MIP_GAP_PADRAO = None            # None = padrão do Gurobi (1e-4); ver pendência do empate do MT em alpha = 1

# --- Instâncias (caminhos relativos à raiz do repositório) ---
INSTANCIA_11 = "data/SPdata/sp11_intermediarias_instancia_completa.txt"   # 11 regiões intermediárias
INSTANCIA_53 = "data/SPdata/sp53_imediatas_instancia_completa.txt"        # 53 regiões imediatas
INSTANCIA_PADRAO = INSTANCIA_11

# --- Capacidade da aproximação contínua ---
Q_BASE = None                    # a definir no passo 6; hoje Q vem fixo do arquivo de instância

# --- Grade de experimentos (ainda sem script que a percorra; tabela_alpha.py usa GRADE_ALPHA) ---
GRADE_P = [2, 3, 4, 5]
GRADE_ALPHA = [0, 0.1, 0.2, 0.3, 0.5, 0.75, 0.8, 1]
GRADE_Q_FATORES = [0.5, 1, 2]    # Q_base/2, Q_base, 2·Q_base (usar quando Q_BASE existir)
