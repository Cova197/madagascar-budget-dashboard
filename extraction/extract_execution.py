"""Extract 2024 execution figures from the Q4 2024 budget execution report (CREB).

Usage:  python extraction/extract_execution.py
Outputs (data/processed/, billions of Ariary):
    execution_2024_categories.csv    table 6: budget general, excluding order operations
    execution_2024_ministeres.csv    tables 12 and 13: by institution
Exit code: 0 = OK, 1 = nothing written (table unreadable or sums differ from printed totals).

"engage" = spending committed, "mandate" = payment order issued. Neither proves payment.
Externally financed investment is not covered by these tables.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "raw" / "execution" / "CREB-4T-2024.pdf"
OUT = ROOT / "data" / "processed"
TOLERANCE = 0.5  # billions: rows are printed rounded to 0.1

# Report codes -> institution names used in dbt/seeds/institution_mapping.csv
NAMES = {
    "01": "Présidence de la République", "02": "Sénat", "03": "Assemblée nationale",
    "04": "Haute Cour constitutionnelle", "05": "Primature", "06": "Conseil du Fampihavanana Malagasy",
    "07": "Commission électorale nationale indépendante (CENI)", "11": "Affaires étrangères",
    "12": "Défense nationale", "13": "Gendarmerie nationale", "14": "Intérieur",
    "15": "Sécurité publique", "16": "Justice", "21": "Économie et Finances",
    "32": "Travail et Fonction publique", "35": "Tourisme", "37": "Communication et Culture",
    "39": "Industrie et Commerce", "44": "Environnement et Développement durable",
    "48": "Agriculture et Élevage", "49": "Pêche et Économie bleue", "51": "Énergie et Hydrocarbures",
    "52": "Eau, Assainissement et Hygiène", "53": "Mines et Ressources stratégiques",
    "60": "Développement numérique et Télécommunications", "64": "Nouvelles villes et Habitat",
    "65": "Travaux publics", "67": "Transports et Météorologie", "68": "Aménagement du territoire",
    "71": "Santé publique", "75": "Jeunesse et Sports", "76": "Population et Solidarités",
    "81": "Éducation nationale", "83": "Enseignement technique et Formation professionnelle",
    "84": "Enseignement supérieur et Recherche", "91": "HCDDED", "92": "CNIDH",
    "93": "Haute Cour de justice",
}


def number(text: str) -> float:
    return float(text.replace(" ", "").replace(",", "."))


def check(label: str, got: list[float], printed: list[float]) -> None:
    print(f"{label:32} extrait={[round(v, 1) for v in got]} imprime={printed}")
    if any(abs(a - b) > TOLERANCE for a, b in zip(got, printed)):
        raise ValueError(f"{label} : sommes differentes des totaux imprimes")


def ministries(pdf) -> pd.DataFrame:
    # number of columns -> (nature, index of the LFR column)
    shapes = {6: ("fonctionnement_hors_solde", 2), 5: ("investissement_interne", 1)}
    rows, totals = [], {}
    for page in pdf.pages:
        for table in page.extract_tables():
            if not table or table[0][0] != "DEPARTEMENTS":
                continue
            nature, start = shapes[len(table[0])]
            for row in table[1:]:
                values = [number(v) for v in row[start:start + 3]]
                match = re.match(r"(\d\d)_", row[0])
                if match:
                    rows.append([2024, NAMES[match[1]], nature, *values])
                else:
                    totals[nature] = values
    data = pd.DataFrame(rows, columns=["annee", "institution_nom", "nature", "prevu_lfr", "engage", "mandate"])
    for nature, _ in shapes.values():
        part = data[data["nature"] == nature]
        check(nature, part[["prevu_lfr", "engage", "mandate"]].sum().tolist(), totals[nature])
    return data


def categories(pdf) -> pd.DataFrame:
    text = "\n".join(page.extract_text() or "" for page in pdf.pages)
    block = text[text.index("Tableau 6 : Exécution du Budget"):]
    block = block[block.index("Catégorie de dépenses"):block.index("Source")]
    amount = r"(\d{1,3}(?: \d{3})*,\d)"
    rows, total = [], None
    for label, *values in re.findall(rf"^(.*?) {amount} {amount} {amount} \d", block, re.M):
        values = [number(v) for v in values]
        if label.startswith("Total"):
            total = values
        else:
            rows.append([2024, label.strip(), *values])
    if total is None or len(rows) != 4:
        raise ValueError("tableau 6 illisible")
    data = pd.DataFrame(rows, columns=["annee", "categorie", "prevu_lfr", "engage", "mandate"])
    check("categories", data[["prevu_lfr", "engage", "mandate"]].sum().tolist(), total)
    return data


def main() -> int:
    try:
        with pdfplumber.open(PDF) as pdf:
            by_category, by_ministry = categories(pdf), ministries(pdf)
    except (ValueError, KeyError) as error:
        print(f"ECHEC : {error}")
        return 1
    for name, data in (("categories", by_category), ("ministeres", by_ministry)):
        data.to_csv(OUT / f"execution_2024_{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
