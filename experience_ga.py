"""Expérience : l'écart du Genetic Algorithm diminue-t-il quand on augmente le nombre de générations ?
Compare, pour n = 20, 50, 100 sur les 2 jeux de données, GA avec 100 / 500 / 1000 générations (3 graines)
à Nearest Neighbor. Référence = meilleur de (NN, GA, NN + 2-opt), comme dans le banc d'essai R.
Écrit resultats/experience_ga.csv et enregistre chaque run dans MLflow si disponible.
Lancer :  python experience_ga.py        (environ 1 à 2 minutes)"""
import csv
import os
import random

import numpy as np

import tracking
import tsp_algos as t
from bench_ci import DATASETS, lire_tsplib, matrice

TAILLES = [20, 50, 100]
GENERATIONS = [100, 500, 1000]
GRAINES = [1, 2, 3]
SEED_ECHANTILLON = 42


def main():
    suivi = tracking.init("tsp-experience-ga")
    lignes = []
    for nom, chemin in DATASETS.items():
        pts = lire_tsplib(chemin)
        for n in TAILLES:
            idx = random.Random(SEED_ECHANTILLON).sample(range(len(pts)), n)
            m = matrice(pts[idx])
            nn = t.executer("Nearest Neighbor", m)
            ga = {g: [t.executer("Genetic Algorithm", m, 50, g, s) for s in GRAINES] for g in GENERATIONS}
            ref = min(nn["distance"], t.reference_2opt(m), *[r["distance"] for rs in ga.values() for r in rs])
            sorties = [("Nearest Neighbor", 0, [nn])] + [("Genetic Algorithm", g, rs) for g, rs in ga.items()]
            for algo, g, rs in sorties:
                dist = float(np.mean([r["distance"] for r in rs]))
                temps = float(np.mean([r["temps"] for r in rs]))
                ecart = 100 * (dist - ref) / ref
                lignes.append([nom, n, algo, g, round(dist, 1), round(temps, 4), round(ecart, 2)])
                tracking.enregistrer(
                    "%s-n%d-%s-g%d" % (nom, n, algo, g),
                    {"dataset": nom, "n": n, "algo": algo, "generations": g, "pop": 50, "runs": len(rs)},
                    {"distance": dist, "temps_s": temps, "ecart_pct": ecart},
                    {"source": "experience_ga"})
    os.makedirs("resultats", exist_ok=True)
    with open("resultats/experience_ga.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Dataset", "n", "Algorithme", "Generations", "Distance", "Temps_s", "Ecart_%"])
        w.writerows(lignes)
    print("| Dataset | n | Algorithme | Générations | Distance | Temps (s) | Écart (%) |\n|---|---|---|---|---|---|---|")
    for l in lignes:
        print("| " + " | ".join(map(str, l)) + " |")
    print("\nSuivi MLflow :", "actif" if suivi else "désactivé (mlflow non installé)")
    print("Écrit : resultats/experience_ga.csv")


if __name__ == "__main__":
    main()
