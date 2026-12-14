# CLAUDE.md

Contexte du projet pour Claude (Claude Code, application Claude Windows).

## Liens du projet
| Ressource | Lien |
|---|---|
| Tableau de bord Looker Studio (privé, compte Google du propriétaire) | https://lookerstudio.google.com/reporting/680ac8cd-6616-40fa-8bc6-b3447476a408 |
| Mode édition du tableau de bord | https://lookerstudio.google.com/reporting/680ac8cd-6616-40fa-8bc6-b3447476a408/edit |
| Console BigQuery du projet | https://console.cloud.google.com/bigquery?project=madagascar-budget-2062 |
| Dépôt GitHub (privé) | https://github.com/Cova197/madagascar-budget-dashboard |

Le tableau de bord n'est pas public : on ne peut l'ouvrir qu'avec le compte Google propriétaire, connecté dans le navigateur (par exemple via Claude in Chrome). Il n'est pas accessible par une requête web anonyme.

## Ce que fait le projet
Lois de finances initiales de Madagascar (PDF) → `extraction/extract_lfi.py` → `data/processed/*.csv` → `extraction/load_bigquery.py` → BigQuery (`mg_budget_raw`) → dbt (`dbt/`) → `mg_budget_marts` → Looker Studio.
Contexte Banque mondiale : `extraction/fetch_world_bank.py` → `data/raw/contexte/world_bank_mdg.csv`.

## Google Cloud
- Projet : `madagascar-budget-2062`, location `EU`. C'est le seul projet à utiliser pour ce dépôt.
- Authentification : `gcloud auth application-default login`. Il n'y a aucune clé dans le dépôt, n'en ajoute pas.
- Variable à définir : `GCP_PROJECT_ID=madagascar-budget-2062`.

## Commandes
```powershell
.\.venv\Scripts\Activate.ps1
$env:GCP_PROJECT_ID = "madagascar-budget-2062"
python extraction\extract_lfi.py        # PDF -> CSV, contrôles inclus
python extraction\fetch_world_bank.py   # contexte Banque mondiale
python extraction\load_bigquery.py      # CSV -> BigQuery
cd dbt; dbt build                       # seed + modèles + 24 tests
```

## Tableau de bord (sources Looker Studio)
- « Budget par institution » → `mg_budget_marts.mart_budget_institution_annee` (année × institution)
- « mart_budget_detail » → `mg_budget_marts.mart_budget_detail` (année × institution × nature)
- `annee` est de type **Texte** dans les deux sources : le filtre Année s'applique aux deux.
- Pages prévues et état d'avancement : `docs/looker-studio.md`. La page 1 (Vue d'ensemble) est faite.

## Points d'attention
- Les montants sont en Ariary courants. Les colonnes `*_prix_constants` sont en Ariary de la dernière année dont l'IPC est publié.
- Les opérations d'ordre sont exclues des marts du tableau de bord. Elles restent dans `fct_budget`.
- 2022 n'existe qu'en version projet de loi (`version_texte`).
- Le secteur est attribué au libellé de chaque année (`dbt/seeds/institution_mapping.csv`), pas à l'institution.
