"""Mini-benchmark pour la CI : petits échantillons de chaque jeu de données.
Écrit resultats/bench_ci.csv + un résumé Markdown dans l'onglet du run GitHub Actions.
Enregistre chaque run dans MLflow si disponible (voir tracking.py).
Échoue (code 1) dans 3 cas :
  1. un algorithme bat l'optimum de Brute Force (impossible : bug) ;
  2. l'écart moyen d'un algorithme dépasse le seuil de seuils.json (régression de qualité) ;
  3. le temps d'un algorithme dépasse le seuil de seuils.json (régression de vitesse)."""
import csv
import json
import os
import random
import sys

import numpy as np

import tracking
import tsp_algos as t

DATASETS = {"mo14185": "data/mo14185.tsp", "mu1979": "data/mu1979.tsp"}
TAILLES = [5, 6, 7, 8]
SEED = 42
ALGOS = ["Brute Force", "Nearest Neighbor", "Genetic Algorithm"]
FICHIER_SEUILS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "seuils.json")


def lire_tsplib(chemin):
    pts, actif = [], False
    with open(chemin) as f:
        for ligne in f:
            ligne = ligne.strip()
            if ligne.startswith("NODE_COORD_SECTION"):
                actif = True
            elif ligne.startswith("EOF"):
                break
            elif actif:
                p = ligne.split()
                pts.append((float(p[1]), float(p[2])))
    return np.array(pts)


def matrice(pts):
    return np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(axis=2))


def verifier(lignes, seuils):
    """Portes de non-régression. lignes = [dataset, n, algo, distance, temps, ecart_%].
    Renvoie la liste des messages d'erreur (liste vide = tout est bon)."""
    erreurs = []
    for a in ALGOS:
        ecarts = [l[5] for l in lignes if l[2] == a]
        temps = [l[4] for l in lignes if l[2] == a]
        if not ecarts:
            continue
        if a in seuils["ecart_moyen_max_pct"] and np.mean(ecarts) > seuils["ecart_moyen_max_pct"][a]:
            erreurs.append("Qualité : écart moyen de %s = %.2f %% (seuil %.1f %%)"
                           % (a, np.mean(ecarts), seuils["ecart_moyen_max_pct"][a]))
        if a in seuils["temps_max_s"] and max(temps) > seuils["temps_max_s"][a]:
            erreurs.append("Vitesse : temps max de %s = %.4f s (seuil %.2f s)"
                           % (a, max(temps), seuils["temps_max_s"][a]))
    return erreurs


def main():
    with open(FICHIER_SEUILS, encoding="utf-8") as f:
        seuils = json.load(f)
    suivi = tracking.init("tsp-benchmark-ci")
    lignes, ok = [], True
    for nom, chemin in DATASETS.items():
        pts = lire_tsplib(chemin)
        for n in TAILLES:
            idx = random.Random(SEED).sample(range(len(pts)), n)
            m = matrice(pts[idx])
            res = {a: t.executer(a, m, 50, 100, SEED) for a in ALGOS}
            opt = res["Brute Force"]["distance"]
            for a, r in res.items():
                ecart = 100 * (r["distance"] - opt) / opt
                lignes.append([nom, n, a, round(r["distance"], 1), round(r["temps"], 5), round(ecart, 2)])
                if r["distance"] < opt - 1e-6:
                    ok = False
                tracking.enregistrer(
                    "%s-n%d-%s" % (nom, n, a),
                    {"dataset": nom, "n": n, "algo": a, "pop": 50, "generations": 100, "seed": SEED},
                    {"distance": r["distance"], "temps_s": r["temps"], "ecart_pct": ecart},
                    {"source": "bench_ci", "commit": os.environ.get("GITHUB_SHA", "local")})

    os.makedirs("resultats", exist_ok=True)
    with open("resultats/bench_ci.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Dataset", "n", "Algorithme", "Distance", "Temps_s", "Ecart_%"])
        w.writerows(lignes)

    resume = ["| Dataset | n | Algorithme | Distance | Temps (s) | Écart (%) |", "|---|---|---|---|---|---|"]
    resume += ["| " + " | ".join(map(str, l)) + " |" for l in lignes]
    texte = "\n".join(resume)
    print(texte)
    print("\nSuivi MLflow :", "actif" if suivi else "désactivé (mlflow non installé)")
    erreurs = verifier(lignes, seuils)
    if not ok:
        erreurs.insert(0, "Un algorithme bat l'optimum (Brute Force) : impossible, il y a un bug.")

    sortie = os.environ.get("GITHUB_STEP_SUMMARY")
    if sortie:
        with open(sortie, "a", encoding="utf-8") as f:
            f.write("## Résultats du mini-benchmark\n\n" + texte + "\n\n")
            f.write("### Portes de non-régression\n\n")
            f.write("\n".join("- ❌ " + e for e in erreurs) if erreurs else "✅ Toutes les portes sont passées.")
            f.write("\n")

    if erreurs:
        print("\nÉCHEC :")
        for e in erreurs:
            print(" -", e)
        sys.exit(1)
    print("\nOK : toutes les portes de non-régression sont passées.")


if __name__ == "__main__":
    main()
