# Cadrage du projet (note interne)

**Décidé le 2026-12-14 :** Looker Studio, période 2019–2026.

## Objectif
- Portfolio : montrer toute la chaîne de la donnée (extraction de PDF, dbt, BigQuery, Looker Studio) sur des données publiques.
- Public : comprendre le budget de l'État en moins de 2 minutes.

## Périmètre MVP
- LFI 2019–2026.
- Dépenses par ministère et institution, et par nature (fonctionnement / investissement).
- Recettes par grandes catégories.
- Contexte : PIB, population, inflation.
- Français et anglais.

## V2
LFR, lois de règlement (exécution), découpage par programme et par région, dette, version en malgache.

## Modèles dbt prévus
- `stg_lfi_depenses`, `stg_lfi_recettes`, `stg_wb_contexte`
- `int_ministere_mapping` : correspondance des noms de ministères d'une année à l'autre (remaniements)
- `fct_budget` (année × ministère × nature × montant), `dim_ministere`, `dim_annee_contexte`
- Tests : somme des ministères = total LFI, unicité (année, ministère, nature), montants ≥ 0

## Pages du tableau de bord
1. Vue d'ensemble · 2. Dépenses · 3. Recettes · 4. En termes réels · 5. Méthodologie

## Plan
| Semaine | Travail |
|---|---|
| 1 | Collecter les PDF, vérifier leur format → `docs/sources.md` |
| 2 | Extraction Python, CSV bruts, contrôles par rapport au Budget citoyen |
| 3 | BigQuery + dbt (correspondance des ministères, modèles, tests) |
| 4 | Looker Studio, pages 1 à 3 |
| 5 | Pages 4 et 5, relecture |
| 6 | README, article LinkedIn FR et EN, mise à jour du CV et du GitHub |

## Risques
- PDF scannés → OCR ou réduction du périmètre.
- Nomenclature des ministères changeante → table de correspondance + regroupement par secteurs.
- Années manquantes → les afficher comme manquantes, sans interpoler.
