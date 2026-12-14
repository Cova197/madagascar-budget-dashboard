# Monter le tableau de bord dans Looker Studio

## 1. Créer le rapport déjà connecté (1 clic)
Ouvre ce lien **connecté avec ton compte Gmail personnel**, celui du projet `madagascar-budget-2062` :

https://lookerstudio.google.com/reporting/create?c.mode=edit&r.reportName=O%C3%B9%20va%20l%27argent%20public%20de%20Madagascar%20%3F&ds.ds0.connector=bigQuery&ds.ds0.type=TABLE&ds.ds0.projectId=madagascar-budget-2062&ds.ds0.datasetId=mg_budget_marts&ds.ds0.tableId=mart_budget_institution_annee&ds.ds0.datasourceName=Budget%20par%20institution&ds.ds1.connector=bigQuery&ds.ds1.type=TABLE&ds.ds1.projectId=madagascar-budget-2062&ds.ds1.datasetId=mg_budget_marts&ds.ds1.tableId=mart_budget_detail&ds.ds1.datasourceName=Budget%20detail%20par%20nature

Clique sur **« Modifier et partager »**, puis **« Ajouter au rapport »**. Le rapport s'ouvre avec deux sources de données :

| Source | Table BigQuery | Grain | Pour |
|---|---|---|---|
| **Budget par institution** | `mart_budget_institution_annee` | année × institution | Indicateurs clés, classements, parts |
| **Budget détail par nature** | `mart_budget_detail` | année × institution × nature | Graphiques empilés (salaires, biens et services, investissement…) |

## 2. Régler les sources (5 min, une seule fois)
Menu **Ressource → Gérer les sources de données ajoutées → Modifier**, pour **chacune des deux sources** :
- `annee` : type **Texte**, agrégation **Aucune**. Sinon Looker additionne les années (2021 + 2022…).
- Champs de montant (`total`, `investissement`, `montant_ariary`…) : type **Nombre**, agrégation **Somme**.
- `part_budget_annee`, `part_invest_externe` : type **Pourcentage**, agrégation **Aucune**. Ne pas les additionner : utiliser plutôt les champs calculés ci-dessous.

**Champs calculés à ajouter dans « Budget par institution »** (bouton « Ajouter un champ ») :

| Nom | Formule | Type |
|---|---|---|
| Budget (Md Ar) | `SUM(total) / 1000000000` | Nombre, 1 décimale |
| Part investissement | `SUM(investissement) / SUM(total)` | Pourcentage |
| Part financement externe | `SUM(investissement_externe) / SUM(investissement)` | Pourcentage |
| Part salaires | `SUM(solde) / SUM(total)` | Pourcentage |

**Dans « Budget détail par nature » :**

| Nom | Formule | Type |
|---|---|---|
| Montant (Md Ar) | `SUM(montant_ariary) / 1000000000` | Nombre, 1 décimale |

## 3. Les pages

> Conseil de mise en page : format 16:9 (Fichier → Paramètres du rapport → 1366 × 768). Un en-tête identique sur chaque page (titre + filtre Année). 2 couleurs principales : une pour le **fonctionnement**, une pour l'**investissement**, et une 3e pour le **financement externe**, réutilisées partout.

### Page 1 — Vue d'ensemble
- **Commande « Liste déroulante »** : `annee`, valeur par défaut 2025, sélection unique.
- **4 tableaux de bord (scorecards)**, source Budget par institution :
  1. Budget (Md Ar)
  2. Part investissement
  3. Part financement externe
  4. Part salaires
- **Barres horizontales** « Les 10 plus gros budgets » : dimension `institution_nom`, métrique Budget (Md Ar), tri décroissant, 10 barres.
- **Anneau (donut)** source détail : dimension `nature_libelle`, métrique Montant (Md Ar).
- **Zone de texte** : « Montants votés dans les lois de finances initiales. 2022 : projet de loi. Hors opérations d'ordre. »

### Page 2 — Où va l'argent : les secteurs
- **Colonnes empilées** : dimension `annee`, répartition `secteur`, métrique Budget (Md Ar). Option : « Empilé à 100 % » pour voir les parts.
- **Tableau croisé dynamique avec carte de chaleur** : lignes `secteur`, colonnes `annee`, métrique Budget (Md Ar). Mise en forme conditionnelle : « carte de chaleur ».
- Filtre Année désactivé sur cette page (on compare les années).

### Page 3 — Comment c'est financé
- **Colonnes empilées** (source détail) : dimension `annee`, répartition `nature_libelle`, métrique Montant (Md Ar).
- **Barres groupées** : dimension `secteur`, métriques `investissement_interne` et `investissement_externe` (somme), pour l'année du filtre.
- **Scorecard avec comparaison** : Part financement externe, avec la comparaison « période précédente » désactivée (années non consécutives) : afficher les 3 années côte à côte avec un tableau simple `annee` × Part financement externe.
- Phrase clé en titre : « En 2025, 71 % de l'investissement public est financé de l'extérieur ».

### Page 4 — Zoom sur une institution
- **Liste déroulante** : `institution_nom`.
- **Colonnes** : dimension `annee`, métrique Budget (Md Ar).
- **Colonnes empilées** (source détail) : `annee` × `nature_libelle`.
- **Tableau** : `annee`, `secteur`, `version_texte`, `solde`, `fonctionnement_hors_solde`, `investissement`, `total`.

### Page 5 — En termes réels (dès que les données Banque mondiale sont chargées)
Champs ajoutés automatiquement à « Budget par institution » après `dbt build` : `total_prix_constants`, `total_par_habitant`, `part_pib`. Ensuite, dans Looker : **Ressource → Gérer les sources → Modifier → Actualiser les champs**.
- Courbes : Budget courant vs prix constants (2025) par `annee`.
- Barres : budget par habitant par secteur.
- Scorecard : dépenses en % du PIB.

### Page 6 — Méthodologie
Texte : sources (lois de finances sur CNLEGIS, Assemblée nationale, CABRI ; Banque mondiale), traitement (extraction PDF → BigQuery → dbt, 26 tests dont le contrôle du total par rapport au « TOTAL GENERAL » de chaque loi), limites (années manquantes, 2022 en version projet, changements de périmètre des ministères), lien vers le dépôt GitHub.

## 4. Partager
**Partager → Gérer l'accès → « Toute personne disposant du lien peut afficher »**. Les lecteurs n'ont pas besoin d'accès à BigQuery : par défaut, la source utilise **tes identifiants (propriétaire)**. Les requêtes restent dans le quota gratuit de BigQuery vu la taille des tables (< 1 Mo).
