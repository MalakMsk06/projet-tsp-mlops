"""Tests des portes de non-régression (bench_ci.verifier) et du suivi (tracking), sans mlflow réel."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import bench_ci
import tracking

SEUILS = json.load(open(bench_ci.FICHIER_SEUILS, encoding="utf-8"))


def lignes_ok():
    return [["mo14185", 8, "Brute Force", 100.0, 0.004, 0.0],
            ["mo14185", 8, "Nearest Neighbor", 105.0, 0.00001, 5.0],
            ["mo14185", 8, "Genetic Algorithm", 100.0, 0.015, 0.0]]


def test_portes_ok():
    assert bench_ci.verifier(lignes_ok(), SEUILS) == []


def test_porte_qualite():
    l = lignes_ok()
    l[2][5] = 50.0                      # GA beaucoup trop mauvais
    erreurs = bench_ci.verifier(l, SEUILS)
    assert len(erreurs) == 1 and "Qualité" in erreurs[0]


def test_porte_vitesse():
    l = lignes_ok()
    l[1][4] = 10.0                      # NN devenu très lent
    erreurs = bench_ci.verifier(l, SEUILS)
    assert len(erreurs) == 1 and "Vitesse" in erreurs[0]


def test_tracking_sans_mlflow_ne_plante_pas():
    ancien = tracking.mlflow
    tracking.mlflow = None
    try:
        assert tracking.init("x") is False
        tracking.enregistrer("run", {"a": 1}, {"b": 2.0})
    finally:
        tracking.mlflow = ancien


def test_tracking_avec_mlflow_simule():
    appels = []

    class Run:
        def __enter__(s): appels.append("start"); return s
        def __exit__(s, *a): appels.append("end")

    class FauxMlflow:
        def set_tracking_uri(s, u): appels.append(("uri", u))
        def set_experiment(s, e): appels.append(("exp", e))
        def start_run(s, run_name=None): appels.append(("run", run_name)); return Run()
        def log_params(s, p): appels.append(("params", p))
        def log_metrics(s, m): appels.append(("metrics", m))
        def set_tags(s, t): appels.append(("tags", t))

    ancien = tracking.mlflow
    tracking.mlflow = FauxMlflow()
    try:
        assert tracking.init("exp") is True
        tracking.enregistrer("r1", {"n": 5}, {"distance": 1}, {"source": "test"})
    finally:
        tracking.mlflow = ancien
    assert ("exp", "exp") in appels and ("metrics", {"distance": 1.0}) in appels
    assert ("tags", {"source": "test"}) in appels and appels[-1] == "end"
