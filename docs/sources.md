# Suivi des sources

Statut : ⬜ à trouver · 🔍 trouvé, à télécharger · ✅ téléchargé · 📝 texte exploitable · 🖼️ scanné (OCR)

Mise à jour : 2026-12-14.

## Où chercher (par ordre d'utilité)
1. **CNLEGIS** (portail législatif de l'État) : `https://cnlegis.gov.mg/uploads/L{année}-{numéro}-VF.pdf`, textes définitifs. Le site est instable et a cessé de répondre après une série de requêtes : y aller doucement.
2. **Assemblée nationale** : fichiers hébergés sur `https://pub-7e0d3a35c1b949698a7ced344fa56252.r2.dev/...`, avec les tomes en annexe des projets de loi. Les anciens liens `assemblee-nationale.mg/wp-content/...` répondent 403.
3. **CABRI** (cabri-sbo.org) : bien fourni pour 2025, mais certains anciens liens sont en 404.

## Lois de finances initiales (LFI)
| Année | Texte | Statut | Fichier local | Source | Notes |
|---|---|---|---|---|---|
| 2019 | Loi n° 2018-0?? (projet n° 034/2018) | ⬜ | | Pistes : CNLEGIS `L2018-034-VF`, `-035-VF`, `-036-VF`, `-041-VF` (ces PDF existent, contenu non identifié) | |
| 2020 | Ordonnance n° 2019-016 du 23/12/2019 | ⬜ | | Fiche CABRI « Order No. 2019-016 » (PDF en 404) ; piste africa-laws.org | Adoptée par ordonnance. LFR Covid : Loi 2020-010 |
| 2021 | Loi n° 2020-013 | ✅ 📝 | `LFI-2021_loi.pdf` | AN (r2) `archives_textes/pl/2020-013/` | Contient le tableau récapitulatif par institution |
| 2022 | Projet de loi n° 018/2021 | ✅ 📝 | `LFI-2022_projet-loi.pdf`, `_tome1/2/3.pdf` | AN (r2) `depot_textes/pl/018-2021/` | ⚠️ Version **projet**, à comparer avec la loi votée. Le Tome 1 a peu de texte |
| 2023 | Loi n° 2022-0?? | ⬜ | | Non trouvé | |
| 2024 | Loi n° 2023-021 | ✅ 📝 | `LFI-2024_loi.pdf` | CNLEGIS `L2023-021-VF.pdf` | Extraite, tous les contrôles passent |
| 2025 | Loi n° 2024-025 | ✅ 📝 | `LFI-2025_loi.pdf`, `LFI-2025_volume2.pdf` | CABRI ; aussi CNLEGIS `L2024-025-VF.pdf` | |
| 2026 | Loi n° 2025-021 du 20/12/2025 | ⬜ | | Pas encore en PDF en ligne (`L2025-021-VF` absent) | LFR 2026 : CNLEGIS `L2026-004-VF.pdf` |

## Autres documents téléchargés
- `LFR-2024_loi.pdf` : Loi n° 2024-003 portant LFR 2024 (pour la V2).

## Ce que contiennent les PDF (vérifié avec pdftotext)
- Tous les PDF téléchargés sont en **texte sélectionnable** : pas d'OCR à prévoir pour 2021, 2022 et 2025.
- **La loi elle-même** contient un tableau `TOTAL GENERAL` des crédits par institution et ministère, ventilé par nature. Il suffit pour le MVP, sans les tomes.
- Le **Tome 2 / Volume 2** donne le détail par programme (utile pour la V2).
- **Code stable des ministères** : par exemple 81 = Ministère de l'Éducation nationale en 2022 comme en 2025. C'est la base de la table `int_ministere_mapping`.
- Unités à confirmer (milliers d'Ariary ?) en lisant les en-têtes des tableaux.

## Budget citoyen (contrôle des totaux)
| Année | Statut | Lien |
|---|---|---|
| 2017 | 🔍 | CABRI / madagascar-tribune (hors période) |
| 2020 | 🔍 | Page UNICEF « Budget des citoyens 2020 » |
| Autres | ⬜ | |

## Contexte
| Donnée | Source | Statut |
|---|---|---|
| PIB nominal (MGA) | Banque mondiale `NY.GDP.MKTP.CN` | ⬜ |
| Population | Banque mondiale `SP.POP.TOTL` | ⬜ |
| Inflation / IPC | INSTAT ou Banque mondiale `FP.CPI.TOTL` | ⬜ |
| Taux de change MGA/USD | BFM ou Banque mondiale `PA.NUS.FCRF` | ⬜ |

## Analyse externe utile
- UNICEF, *Analyse du budget national de Madagascar 2026* (PDF) : pour contrôler les chiffres 2026.
