#!/usr/bin/env bash
# OPTIONNEL : versionner les données avec DVC (Data Version Control).
# ATTENTION : après ce script, les .tsp ne sont plus dans Git mais dans un stockage DVC.
# Il faut alors un stockage distant (étape 3) ET ajouter "dvc pull" dans la CI, sinon la CI ne trouvera plus les données.
# Pour ce mini-projet, l'intégrité des données est déjà vérifiée par donnees.sha256 + tests/test_donnees.py.
set -e
pip install "dvc>=3"
dvc init
git rm -r --cached data/*.tsp
dvc add data/mo14185.tsp data/mu1979.tsp data/d1655.tsp
git add data/*.dvc data/.gitignore .dvc .dvcignore
git commit -m "Versionner les données avec DVC"
echo "3) Stockage distant (exemples) :"
echo "   dvc remote add -d stockage /chemin/partage     # ou s3://..., gdrive://..."
echo "   dvc push"
