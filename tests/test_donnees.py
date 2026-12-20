"""Versionnage / validation des données : les fichiers .tsp n'ont pas été modifiés et sont cohérents."""
import hashlib
import os
import re

RACINE = os.path.join(os.path.dirname(__file__), "..")


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def test_empreintes_des_donnees():
    """Chaque fichier de data/ correspond à l'empreinte enregistrée dans donnees.sha256."""
    with open(os.path.join(RACINE, "donnees.sha256")) as f:
        for ligne in f:
            empreinte, nom = ligne.split()
            assert sha256(os.path.join(RACINE, "data", nom)) == empreinte, nom + " a été modifié"


def test_dimension_et_identifiants():
    """DIMENSION annoncée = nombre de lignes de coordonnées ; identifiants 1..N sans trou."""
    dossier = os.path.join(RACINE, "data")
    fichiers = [f for f in os.listdir(dossier) if f.endswith(".tsp")]
    assert fichiers
    for nom in fichiers:
        texte = open(os.path.join(dossier, nom)).read()
        dim = int(re.search(r"DIMENSION\s*:\s*(\d+)", texte).group(1))
        bloc = texte.split("NODE_COORD_SECTION")[1].split("EOF")[0].split("\n")
        lignes = [l.split() for l in bloc if l.strip()]
        assert len(lignes) == dim, nom
        assert [int(l[0]) for l in lignes] == list(range(1, dim + 1)), nom
