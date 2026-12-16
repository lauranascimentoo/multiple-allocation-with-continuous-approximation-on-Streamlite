"""CVRP SCF do PDF; SDVRP e MTZ indexado são extensões documentadas."""
import math
import gurobipy as gp
from gurobipy import GRB
from otimizacao.optimizer_interface import OptimizerInterface


class CVRPOptimizer(OptimizerInterface):
    def config_solution(self, id_deposito, clientes, demanda, matriz_custos,
                        capacidade_Q, nomes_clientes=None, num_veiculos_K=5,
                        formulacao='SCF', split_delivery=False, distancia_maxima=None,
                        custo_km=1.0, custo_fixo_veiculo=0.0, entrega_minima=1e-5,
                        tempo_maximo_segundos=None):
        self._configured = False
        self._result = None
        C = list(clientes)
        if len(set(C)) != len(C) or id_deposito in C:
            raise ValueError('Clientes duplicados ou depósito incluído entre clientes.')
        if not math.isfinite(capacidade_Q) or capacidade_Q <= 0:
            raise ValueError('Q deve ser finito e positivo.')
        if isinstance(num_veiculos_K, bool) or int(num_veiculos_K) != num_veiculos_K or num_veiculos_K < 1:
            raise ValueError('K deve ser inteiro positivo.')
        if set(demanda) != set(C) or any(not math.isfinite(demanda[i]) or demanda[i] <= 0 for i in C):
            raise ValueError('Informe exatamente os clientes ativos, com demandas finitas positivas (PDF).')
        if formulacao not in {'SCF', 'MTZ'} or (split_delivery and formulacao != 'SCF'):
            raise ValueError('Split Delivery exige SCF; MTZ é referência de atendimento único.')
        for value in (custo_km, custo_fixo_veiculo):
            if not math.isfinite(value) or value < 0:
                raise ValueError('Custos devem ser finitos e não negativos.')
        if distancia_maxima is not None and (not math.isfinite(distancia_maxima) or distancia_maxima <= 0):
            raise ValueError('Dmax operacional deve ser finito e positivo ou None.')
        if not math.isfinite(entrega_minima) or entrega_minima <= 0:
            raise ValueError('Entrega mínima numérica deve ser finita e positiva.')
        if tempo_maximo_segundos is not None and (not math.isfinite(tempo_maximo_segundos) or tempo_maximo_segundos <= 0):
            raise ValueError('Tempo máximo deve ser finito e positivo ou None.')
        V = [id_deposito] + C
        A = [(i, j) for i in V for j in V if i != j]
        if any((i, j) not in matriz_custos or not math.isfinite(matriz_custos[i, j]) or matriz_custos[i, j] < 0 for i, j in A):
            raise ValueError('Informe distâncias finitas não negativas para todos os arcos dirigidos.')
        self.data = dict(id_deposito=id_deposito, clientes=C, demanda=dict(demanda),
                         matriz_custos={a: float(matriz_custos[a]) for a in A},
                         capacidade_Q=float(capacidade_Q), num_veiculos_K=int(num_veiculos_K),
                         nomes_clientes=dict(nomes_clientes or {}), formulacao=formulacao,
                         split_delivery=bool(split_delivery), distancia_maxima=distancia_maxima,
                         custo_km=float(custo_km), custo_fixo_veiculo=float(custo_fixo_veiculo),
                         entrega_minima=float(entrega_minima), tempo_maximo_segundos=tempo_maximo_segundos)
        self._configured = True

    def calc_solution(self):
        if not self.is_configured():
            raise RuntimeError('Configure o CVRP primeiro.')
        p = self.data
        C, depot, q = p['clientes'], p['id_deposito'], p['demanda']
        V, Q, K = [depot] + C, p['capacidade_Q'], range(p['num_veiculos_K'])
        A = list(p['matriz_custos'])
        AK = [(i, j, k) for i, j in A for k in K]
        split = p['split_delivery']
        with gp.Env(empty=True) as env:
            env.setParam('OutputFlag', 1)
            env.start()
            with gp.Model('cvrp_' + p['formulacao'].lower(), env=env) as m:
                # Nenhum TimeLimit. Exige fechamento do gap, nas tolerâncias numéricas.
                m.Params.MIPGap = 0.0
                m.Params.MIPGapAbs = 0.0
                m.Params.FeasibilityTol = 1e-9
                m.Params.IntFeasTol = 1e-9
                if p['tempo_maximo_segundos'] is not None:
                    m.Params.TimeLimit = float(p['tempo_maximo_segundos'])
                x = m.addVars(AK, vtype=GRB.BINARY, name='x')
                y = m.addVars(C, K, vtype=GRB.BINARY, name='y')
                z = m.addVars(K, vtype=GRB.BINARY, name='z')
                a = m.addVars(C, K, lb=0, name='a') if split else None
                delivery = {(i, k): a[i, k] if split else q[i] * y[i, k] for i in C for k in K}
                for i in C:
                    if split:
                        # Normalização evita que demanda muito pequena seja aceita como zero.
                        m.addConstr(gp.quicksum(a[i, k] / q[i] for k in K) == 1, name=f'demanda[{i}]')
                        for k in K:
                            m.addConstr(a[i, k] / q[i] <= y[i, k], name=f'entrega_visita[{i},{k}]')
                            minimum = min(q[i], p['entrega_minima'])
                            m.addConstr(a[i, k] / minimum >= y[i, k], name=f'entrega_positiva[{i},{k}]')
                    else:
                        m.addConstr(gp.quicksum(y[i, k] for k in K) == 1, name=f'atendimento[{i}]')
                for k in K:
                    m.addConstr(gp.quicksum(x[depot, j, k] for j in C) == z[k], name=f'saida[{k}]')
                    m.addConstr(gp.quicksum(x[i, depot, k] for i in C) == z[k], name=f'retorno[{k}]')
                    for i in C:
                        m.addConstr(gp.quicksum(x[i, j, k] for j in V if j != i) == y[i, k], name=f'grau_saida[{i},{k}]')
                        m.addConstr(gp.quicksum(x[j, i, k] for j in V if j != i) == y[i, k], name=f'grau_entrada[{i},{k}]')
                        m.addConstr(y[i, k] <= z[k], name=f'ativacao[{i},{k}]')
                    m.addConstr(gp.quicksum(delivery[i, k] for i in C) <= Q * z[k], name=f'capacidade[{k}]')
                    if p['distancia_maxima'] is not None:
                        m.addConstr(gp.quicksum(p['matriz_custos'][i, j] * x[i, j, k] for i, j in A) <= p['distancia_maxima'] * z[k], name=f'distancia[{k}]')
                m.addConstr(gp.quicksum(z[k] for k in K) <= len(K), name='frota')
                m.addConstrs((z[k] >= z[k + 1] for k in range(len(K) - 1)), name='simetria')
                if p['formulacao'] == 'SCF':
                    f = m.addVars(AK, lb=0, name='f')
                    for k in K:
                        for i in C:
                            m.addConstr(gp.quicksum(f[j, i, k] - f[i, j, k] for j in V if j != i) == delivery[i, k], name=f'fluxo_cliente[{i},{k}]')
                            m.addConstr(f[i, depot, k] == 0, name=f'retorno_vazio[{i},{k}]')
                        m.addConstr(gp.quicksum(f[depot, j, k] for j in C) == gp.quicksum(delivery[i, k] for i in C), name=f'carga_deposito[{k}]')
                    m.addConstrs((f[i, j, k] <= Q * x[i, j, k] for i, j, k in AK), name='fluxo_arco')
                    if split:
                        # Fluxo auxiliar de unidades de visita: independe de a, q e epsilon.
                        # Somar conservação em ciclo desconectado daria 0 = soma y > 0.
                        h = m.addVars(AK, lb=0, name='h_conectividade')
                        for k in K:
                            for i in C:
                                m.addConstr(gp.quicksum(h[j, i, k] - h[i, j, k] for j in V if j != i) == y[i, k], name=f'conexao[{i},{k}]')
                                m.addConstr(h[i, depot, k] == 0)
                            m.addConstr(gp.quicksum(h[depot, j, k] for j in C) == gp.quicksum(y[i, k] for i in C))
                        m.addConstrs((h[i, j, k] <= len(C) * x[i, j, k] for i, j, k in AK), name='conexao_arco')
                else:
                    # Referência MTZ indexada: mesma região viável, custos e Dmax da SCF tradicional.
                    u = m.addVars(C, K, lb=0, ub=Q, name='u')
                    for i in C:
                        for k in K:
                            m.addConstr(u[i, k] >= q[i] * y[i, k])
                            m.addConstr(u[i, k] <= Q * y[i, k])
                            for j in C:
                                if i != j:
                                    m.addConstr(u[j, k] >= u[i, k] + q[j] * y[j, k] - Q * (1 - x[i, j, k]))
                m.setObjective(p['custo_km'] * gp.quicksum(p['matriz_custos'][i, j] * x[i, j, k] for i, j, k in AK) + p['custo_fixo_veiculo'] * gp.quicksum(z[k] for k in K), GRB.MINIMIZE)
                m.update()
                counts = dict(variaveis_binarias=m.NumBinVars, variaveis_continuas=m.NumVars - m.NumBinVars, restricoes=m.NumConstrs)
                print(f'\n[CVRP {p["formulacao"]} split={split} CD={depot}] Q={Q} K={len(K)} | {counts}', flush=True)
                last = [-10.0]
                def progress(model, where):
                    if where != GRB.Callback.MIP:
                        return
                    runtime = model.cbGet(GRB.Callback.RUNTIME)
                    if runtime - last[0] < 10:
                        return
                    last[0] = runtime
                    obj = model.cbGet(GRB.Callback.MIP_OBJBST)
                    bound = model.cbGet(GRB.Callback.MIP_OBJBND)
                    gap = abs(obj - bound) / max(abs(obj), 1e-10) if model.cbGet(GRB.Callback.MIP_SOLCNT) else None
                    print(f'[CVRP CD={depot}] Runtime: {runtime:.2f} | Best objective: {obj} | Best bound: {bound} | Gap: {gap} | Explored nodes: {model.cbGet(GRB.Callback.MIP_NODCNT)}', flush=True)
                m.optimize(progress)
                feasible = m.SolCount > 0
                optimal = m.Status == GRB.OPTIMAL
                result = dict(success=optimal, otimo_comprovado=optimal, solucao_viavel=feasible,
                              status=m.Status, id_deposito=depot, formulacao=p['formulacao'], split_delivery=split,
                              parametros_operacionais={key: p[key] for key in ('capacidade_Q', 'num_veiculos_K', 'distancia_maxima', 'custo_km', 'custo_fixo_veiculo', 'entrega_minima', 'split_delivery')},
                              rotas={}, arcos_ativos=[], entregas_por_veiculo={},
                              valor_objetivo=float(m.ObjVal) if feasible else None,
                              best_objective=float(m.ObjVal) if feasible else None,
                              best_bound=float(m.ObjBound) if math.isfinite(m.ObjBound) else None,
                              gap=float(m.MIPGap) if feasible else None,
                              explored_nodes=float(m.NodeCount), runtime=float(m.Runtime), **counts)
                print(f'[CVRP FINAL CD={depot}] Status: {m.Status} | Runtime: {result["runtime"]:.3f} | Best objective: {result["best_objective"]} | Best bound: {result["best_bound"]} | Gap: {result["gap"]} | Explored nodes: {result["explored_nodes"]} | Ótimo comprovado: {optimal}', flush=True)
                if feasible:
                    for k in K:
                        arcs = [(i, j) for i, j in A if x[i, j, k].X > .5]
                        if not arcs:
                            continue
                        name = f'veiculo_{k + 1}'
                        nav = dict(arcs)
                        route = [depot]
                        while True:
                            if route[-1] not in nav or len(route) > len(C) + 1:
                                raise ValueError('Reconstrução inválida ou subciclo.')
                            route.append(nav[route[-1]])
                            if route[-1] == depot:
                                break
                        if len(route) - 1 != len(arcs):
                            raise ValueError('Arcos desconectados da rota do depósito.')
                        result['rotas'][name] = route
                        result['arcos_ativos'].extend(arcs)  # Multiconjunto no SDVRP!
                        result['entregas_por_veiculo'][name] = {i: float(a[i, k].X) if split else float(q[i]) for i in route[1:-1]}
                    result.update(validar_rotas(result, p))
                self._result = result
                return result

    def get_results(self):
        return self._result


def validar_rotas(result, p):
    """Auditoria independente das variáveis: percorre rotas e recomputa quantidades/custo."""
    depot, q, Q = p['id_deposito'], p['demanda'], p['capacidade_Q']
    totals = {i: 0.0 for i in q}
    visits = {i: 0 for i in q}
    details, arcs = {}, []
    if len(result['rotas']) > p['num_veiculos_K']:
        raise ValueError('Frota excedida.')
    for vehicle, route in result['rotas'].items():
        if len(route) < 3 or route[0] != depot or route[-1] != depot or depot in route[1:-1] or len(set(route[1:-1])) != len(route[1:-1]):
            raise ValueError('Rota não é um ciclo simples pelo depósito.')
        deliveries = result['entregas_por_veiculo'][vehicle]
        if set(deliveries) != set(route[1:-1]):
            raise ValueError('Entregas e visitas divergem.')
        for i, amount in deliveries.items():
            if i not in q or not math.isfinite(amount) or amount <= 0:
                raise ValueError('Entrega inválida, nula ou sem demanda original.')
            if p['split_delivery'] and amount / min(q[i], p['entrega_minima']) < 1 - 1e-6:
                raise ValueError('Visita com entrega abaixo da precisão configurada.')
            totals[i] += amount
            visits[i] += 1
        load = sum(deliveries.values())
        if load > Q + 1e-7 * max(1, Q):
            raise ValueError('Capacidade excedida.')
        pairs = list(zip(route, route[1:]))
        arcs.extend(pairs)
        distance = sum(p['matriz_custos'][pair] for pair in pairs)
        if p['distancia_maxima'] is not None and distance > p['distancia_maxima'] + 1e-6:
            raise ValueError('Dmax excedido.')
        details[vehicle] = dict(distancia=distance, quantidade_entregue=load, utilizacao=load / Q,
                                custo_operacional=p['custo_km'] * distance + p['custo_fixo_veiculo'])
    from collections import Counter
    if Counter(arcs) != Counter(map(tuple, result['arcos_ativos'])):
        raise ValueError('Multiconjunto de arcos diverge das rotas.')
    for i in q:
        if abs(totals[i] / q[i] - 1) > 1e-6 or (not p['split_delivery'] and visits[i] != 1):
            raise ValueError('Demanda não conservada ou atendimento único violado.')
    cost = sum(v['custo_operacional'] for v in details.values())
    if not math.isclose(cost, result['valor_objetivo'], abs_tol=1e-6, rel_tol=1e-7):
        raise ValueError('Custo reconstruído diverge do objetivo.')
    return dict(rotas_validadas=True, detalhes_rotas=details, demanda_original=dict(q),
                demanda_entregue=totals, distancia_total=sum(v['distancia'] for v in details.values()),
                custo_operacional=cost, numero_veiculos=len(details))
