"""Suivi d'expériences avec MLflow (optionnel).
Si mlflow n'est pas installé, toutes les fonctions ne font rien : le projet marche quand même.
Base locale par défaut : mlflow.db (SQLite). Changer avec la variable MLFLOW_TRACKING_URI.
Voir les runs :  mlflow ui --backend-store-uri sqlite:///mlflow.db"""
import os

try:
    import mlflow
except ImportError:          # mlflow absent : le suivi est simplement désactivé
    mlflow = None

URI_PAR_DEFAUT = "sqlite:///mlflow.db"


def disponible():
    return mlflow is not None


def init(experience):
    """Choisit la base de suivi et l'expérience. Renvoie True si le suivi est actif."""
    if mlflow is None:
        return False
    mlflow.set_tracking_uri(os.environ.get("MLFLOW_TRACKING_URI", URI_PAR_DEFAUT))
    mlflow.set_experiment(experience)
    return True


def enregistrer(nom_run, params, metriques, tags=None):
    """Enregistre un run : paramètres + métriques (+ tags). Sans effet si mlflow est absent."""
    if mlflow is None:
        return
    with mlflow.start_run(run_name=nom_run):
        mlflow.log_params(params)
        mlflow.log_metrics({k: float(v) for k, v in metriques.items()})
        if tags:
            mlflow.set_tags(tags)
