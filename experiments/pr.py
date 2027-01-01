from structure import instance,solution
from algorithms import grasp
from itertools import combinations
import time 
import csv
import random

random.seed(1)  # para que los resultados sean reproducibles
# Ahora dada una iteración de GRASP el objetivo será ir combinando caminos para ver si mejoran
# Given an alpha we combine 2 solutions to get a better one
def gpr(sol1,sol2,deadline):  # sol1 y sol2 los pasamos como una lista y en resultados esta la informacion,a instancia..
    mejor= sol1 if sol1['of']>sol2['of']else sol2 # mejor of hasta el momento
    inst=sol1['instance']#sol1 y sol2 son de la misma instancia
    actual=sol1['sol']
    while actual!=sol2['sol'] and time.perf_counter()<deadline:
        vecinos=[]
        salen=[x for x in actual if x not in sol2['sol']]
        entran=[x for x in sol2['sol'] if x not in actual]
        if not salen or not entran:
            break
        for y in salen:
            for x in entran:
                vecino=solution.createEmptySolution(inst)
                vecino['sol']=(actual-{y})|{x}
                vecino['of']=solution.evaluate(vecino)
                vecinos.append(vecino)
        if not vecinos:
            break
        actual_dic=max(vecinos,key=lambda a:a['of'])
        actual=actual_dic['sol']
        if actual_dic['of']>mejor['of']:
            mejor=actual_dic
    return mejor

def run_grasp_pr_csv(inst, alpha=0.5, n_elite=10, pr_budget_s=5.0):
    t0 = time.perf_counter()

    # GRASP genera el conjunto élite
    eliteset = []
    best = None
    t_best = 0.0
    for i in range(n_elite):
        sol = grasp.execute(inst, 10, alpha)
        eliteset.append(sol)
        if best is None or sol['of'] > best['of']:
            best = sol
            t_best = time.perf_counter() - t0
    best_elite_of=best['of']
    t_grasp = time.perf_counter() - t0
    # Fase 2: Path Relinking entre todas las parejas (máximo pr_budget_s)
    deadline = time.perf_counter() + pr_budget_s
    total_pairs = 0
    hit=0
    t_pr_start = time.perf_counter()
    for s1, s2 in combinations(eliteset, 2):
        if time.perf_counter() >= deadline:
            break
        mejor = gpr(s1, s2, deadline)
        total_pairs += 1
        if mejor['of'] > best['of']:
            hit+=1
            print(f"Mejor combinacion: {mejor['of']}")
            best = mejor
            t_best = time.perf_counter() - t0
    t_pr= time.perf_counter() - t_pr_start

    return {
        "z_best": best['of'],
        "Dev": round(100*(best['of'] - best_elite_of)/best_elite_of,6),
        "Hits": hit,
        "t_best": t_best,
        "t_grasp": t_grasp,
        "t_pr": t_pr,
        "t_total": t_grasp + t_pr,
        "pr_pairs": total_pairs,
    }
paths=["MDG-a_1_100_m10.txt","MDG-a_4_100_m10.txt","MDG-a_10_100_m10.txt","MDG-a_12_100_m10.txt","MDG-a_14_100_m10.txt","MDG-a_20_100_m10.txt","MDG-a_2_n500_m50.txt","MDG-a_5_n500_m50.txt","MDG-a_6_n500_m50.txt","MDG-a_9_n500_m50.txt","MDG-a_13_n500_m50.txt","MDG-a_16_n500_m50.txt","MDG-a_17_n500_m50.txt","MDG-a_19_n500_m50.txt","MDG-a_20_n500_m50.txt"]
def main(paths, csv_out="experiments/pr.csv"):
    with open(csv_out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["instance", "z_best","Dev", "Hits", "t_best", "t_grasp", "t_pr", "t_total"],extrasaction="ignore")
        writer.writeheader()
        i=0
        for path in paths:
            inst = instance.readInstance("instances/" + path)
            if i>=6:
                result = run_grasp_pr_csv(inst,0.5,n_elite=10,pr_budget_s=80.0)
            else:
                result = run_grasp_pr_csv(inst)
            i+=1
            result["instance"] = path
            writer.writerow(result)
            f.flush()  # guarda cada fila al terminar su instancia

