# Suivi des sources

Statut : ⬜ à trouver · 🔍 trouvé, à télécharger · ✅ téléchargé · 📝 texte exploitable · 🖼️ scanné (OCR)

Mise à jour : 2026-12-15.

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
| 2023 | Loi n° 2022-015 | ⬜ | | Introuvable en version exploitable au 15/12/2026 (voir « LFI 2023 » plus bas) | |
| 2024 | Loi n° 2023-021 | ✅ 📝 | `LFI-2024_loi.pdf` | CNLEGIS `L2023-021-VF.pdf` | Extraite, tous les contrôles passent |
| 2025 | Loi n° 2024-025 | ✅ 📝 | `LFI-2025_loi.pdf`, `LFI-2025_volume2.pdf` | CABRI ; aussi CNLEGIS `L2024-025-VF.pdf` | |
| 2026 | Loi n° 2025-021 du 20/12/2025 | ⬜ | | Introuvable en version exploitable au 15/12/2026 (voir « Budget 2026 » plus bas) | Le tableau de bord montre la LFR 2026 à la place |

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

## Budget 2026 (recherche du 15/12/2026)

### Ce qui est utilisé
| Document | Fichier local | Source | Notes |
|---|---|---|---|
| Loi n° 2026-004 portant LFR 2026 (adoptée par l'Assemblée le 22/06/2026, décision HCC du 15/07/2026) | `data/raw/lois_finances/LFR-2026_tableau_institutions.csv` (transcription) | CNLEGIS `L2026-004-VF.pdf`, page 42/50 | Tableau de répartition par institutions et ministères, en milliers d'Ariary. Le PDF n'a pas pu être téléchargé depuis l'environnement de travail (accès refusé par le réseau) : le tableau a été transcrit depuis une copie lue le 14/12/2026, puis vérifié par 156 contrôles arithmétiques (lignes, totaux de section, total général 19 655 997 196). À remplacer par l'extraction normale dès que le PDF est dans `data/raw/`. |
| Compte rendu d'exécution budgétaire, 1ᵉʳ trimestre 2026 | `data/raw/execution/CREB-1T-2026_tableaux.csv` (transcription) | dgbf.mg, page Transparence (`creb-1t-2026-…pdf`) | Situation au 31/03/2026, comparée à la LFI 2026. Tableaux 6 (catégories), 12 (fonctionnement hors solde par ministère) et 16 (investissement interne par ministère), en milliards d'Ariary. Sommes contrôlées contre les totaux imprimés. |
| Projections FMI 2026 | `data/raw/contexte/fmi_weo_projections.csv` | FMI DataMapper (Perspectives de l'économie mondiale) : `LP`, `NGDP_RPCH`, `PCPIPCH` | Population 32,3 M, croissance réelle 3,8 %, inflation 8,4 %. Servent à prolonger d'un an les séries Banque mondiale. |

### Ce qui n'a pas été trouvé
- **LFI 2026 (Loi n° 2025-021)** : CNLEGIS `L2025-021-VF.pdf` renvoie vers la page d'accueil. Les tomes 2 et 3 sont listés sur mef.gov.mg (`…/2026/janv/TOME 2 Loi 015-2025 LF2026 …`) mais le site du ministère était hors ligne. Le tome 2 sur dgbf.mg (`/api/textes/7/download`) ne se lit pas en ligne. Le budget des citoyens LFI 2026 n'existe que sur Google Drive, illisible ici. La page « Loi de Finances » de dgbf.mg répond 404.
- **Exécution 2026 après mars** : la page Transparence de dgbf.mg ne publie pas encore de 2ᵉ ou 3ᵉ trimestre 2026 (ni le 4ᵉ trimestre 2025).
- Chiffres LFI 2026 connus indirectement (tableau 6 du CREB 1T 2026, milliards d'Ariary) : solde 4 852,8 ; fonctionnement hors solde 2 029,5 ; investissement 8 902,0 ; intérêts 980,4 ; total 16 764,6.

### Changements de périmètre des ministères en 2026 (LFR 2026)
- La Présidence devient « Présidence de la Refondation de la République » ; création d'un **Ministère chargé de la Refondation**.
- L'**Intérieur** reprend la décentralisation (rattachée à l'Aménagement du territoire en 2025).
- **Agriculture et Souveraineté alimentaire** d'un côté, **Élevage** de l'autre ; une ligne résiduelle « Agriculture et Élevage » (15 milliards, surtout des salaires) subsiste.
- **Industrialisation et Développement du secteur privé** et **Commerce et Consommation** remplacent le ministère commun de 2025.
- Nouvel organe constitutionnel : le **Conseil économique, social et culturel**.
- « Nouvelles villes et Habitat » n'apparaît plus.

Comparer 2026 à 2025 revient donc à comparer une loi rectificative à une loi initiale, avec ces changements de périmètre.

## Analyse externe utile
- UNICEF, *Analyse du budget national de Madagascar 2026* (PDF) : pour contrôler les chiffres 2026.

## Recherche du 15/12/2026 : LFI 2023 et exécution 2025

### Exécution 2025 (1ᵉʳ semestre) : ajoutée

| Document | Fichier local | Source | Notes |
|---|---|---|---|
| Compte rendu d'exécution budgétaire, 2ᵉ trimestre 2025 (publié le 31/07/2025) | `data/raw/execution/CREB-2T-2025_tableaux.csv` (transcription) | dgbf.mg, page Transparence, lien court vers Google Drive (fichier `CREB-2T-2025.pdf`, 29 pages, logo du MEF) | Situation au 30/06/2025, comparée à la LFI 2025, en milliards d'Ariary. Tableau 6 page 11 (catégories, colonnes LFI, Modifiés, Engagés), tableau 12 pages 14-15 (fonctionnement hors solde par ministère), tableau 16 page 21 (investissement sur financement interne par ministère). Le PDF n'a pas pu être téléchargé depuis l'environnement de travail : il a été lu dans le visualiseur Google Drive le 15/12/2026 et transcrit. Sommes contrôlées contre les totaux imprimés, et tableau 6 contre les tableaux 12 et 16. L'en-tête du tableau 16 indique « milliers d'Ariary » alors que les montants sont en milliards (ils correspondent au tableau 6). Le rapport ne donne ni mandaté ni payé. |

Autres rapports 2025 repérés :
- **1ᵉʳ trimestre 2025** : sur dgbf.mg (lien court vers Google Drive), non utilisé puisque le 2ᵉ trimestre est plus récent.
- **3ᵉ trimestre 2025** : seulement un projet (`Projet_CREB_3T 2025_v19.01.pdf`) listé sur mef.gov.mg, site hors ligne le 15/12/2026.
- **4ᵉ trimestre 2025 (année complète)** : introuvable.

### LFI 2023 (Loi n° 2022-015) : non trouvée

- **mef.gov.mg** : la loi promulguée et ses tomes sont listés (`lfi2023/LFI2023_N°2022-015_PROMULGUEE_FR.pdf`, tomes 1 à 3), mais le site était hors ligne le 15/12/2026.
- **CNLEGIS** : `L2022-015-VF.pdf` renvoie vers la page d'accueil.
- **dgfag.mg** : la page LFI cite la loi sans lien de téléchargement.
- **Assemblée nationale** : seulement le corps de la loi amendée (errata du 16/12/2022), sans le tableau par institution.
- **CABRI** : seulement le tome 2 livre 1 du **projet** (n° 017/2022), trop long pour être lu en entier ici. Ce n'est pas la loi votée.
- Le CREB 4T 2023 déjà dans `data/raw/execution/` donne les crédits LFI 2023 par catégorie, mais pas par institution sous la forme des autres années.

## Ajouts du 14/12/2026 : exécution 2023 et douanes (✅ téléchargés)

| Document | Fichier | Source |
|---|---|---|
| Compte rendu d'exécution 4T 2023 | `data/raw/execution/CREB-4T-2023.pdf` | dgbf.mg, rubrique Transparence |
| Évolution des recettes douanières 2005-2025 | `data/raw/douanes/EVOREC_2005_decembre_2025.xlsx` | douanes.gov.mg |
| Tableau de bord DGD, décembre 2024 | `data/raw/douanes/tdb_DECEMBRE_2024-1.pdf` | douanes.gov.mg |
| Tarif des douanes 2026, à jour de la LFR | `data/raw/douanes/TARIF-DES-DOUANES-2026-MAJ-LFR.pdf` | douanes.gov.mg |
| Code des douanes après LFI 2026 | `data/raw/douanes/CODE-DES-DOUANES-APRES-LFI-2026.pdf` | douanes.gov.mg |

Le tableau de bord de décembre 2025 n'est publié qu'en images sur le site, sans fichier à télécharger.

## Indicateurs économiques (vérifiés le 15/12/2026)

Les fichiers `data/processed/macro_*.csv` reprennent maintenant une seule source par série, de 2000 à 2025, au lieu d'un mélange de sites secondaires.

| Fichier | Indicateur | Source | Version |
|---|---|---|---|
| `macro_gdp.csv` | PIB courant, PIB par habitant, croissance réelle | Banque mondiale `NY.GDP.MKTP.CD`, `NY.GDP.PCAP.CD`, `NY.GDP.MKTP.KD.ZG` | mise à jour du 11/11/2026 |
| `macro_population.csv` | Population | Banque mondiale `SP.POP.TOTL` | idem |
| `macro_inflation.csv` | Inflation (prix à la consommation) | Banque mondiale `FP.CPI.TOTL.ZG` | idem |
| `macro_taux_change.csv` | Ariary pour 1 USD, moyenne annuelle | Banque mondiale `PA.NUS.FCRF` | idem |
| `macro_fiscalite.csv` | Recettes fiscales en % du PIB | Banque mondiale `GC.TAX.TOTL.GD.ZS` | idem (2025 pas encore publié) |
| `macro_commerce.csv` | Biens et services, exportations et importations (balance des paiements) | Banque mondiale `BX.GSR.MRCH.CD`, `BM.GSR.MRCH.CD`, `BX.GSR.NFSV.CD`, `BM.GSR.NFSV.CD` ; solde = exportations − importations de biens | idem |
| `macro_compte_courant.csv` | Compte courant en % du PIB | Banque mondiale `BN.CAB.XOKA.GD.ZS` | idem |
| `macro_ide.csv` | IDE entrants nets | Banque mondiale `BX.KLT.DINV.CD.WD` | idem |
| `macro_dette.csv` | Dette publique brute en % du PIB | FMI, Perspectives de l'économie mondiale, `GGXWDG_NGDP` (DataMapper) ; 2025 = estimation | copie du 01/12/2026 |
| `macro_dette.csv` | Dette extérieure en % du PIB | Calcul : encours Banque mondiale `DT.DOD.DECT.CD` ÷ PIB `NY.GDP.MKTP.CD` | mise à jour du 11/11/2026 |
| `macro_aide.csv` | Aide publique au développement nette reçue | Banque mondiale `DT.ODA.ODAT.CD` (2024 et 2025 pas encore publiés) | idem |

À noter : les importations de la balance des paiements ne comptent ni le fret ni l'assurance, elles sont donc plus basses que les chiffres des douanes. `macro_aide.csv` n'est pas affiché dans le tableau de bord.
