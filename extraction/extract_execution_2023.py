"""Extract 2023 execution figures, including actual payments, from the Q4 2023 report (CREB).

Usage:  python extraction/extract_execution_2023.py
Outputs (data/processed/, billions of Ariary):
    execution_2023_categories.csv    table 5 (interest, pay, operations) and table 17 (internal investment)
    execution_2023_ministeres.csv    tables 11 and 17, by institution
Forecasts come from the initial finance law (LF 2023), not an amended one.
Exit code: 0 = OK, 1 = nothing written (table unreadable or sums differ from printed totals).
"""

from __future__ import annotations

import re
import sys

import pandas as pd
import pdfplumber

from extract_execution import NAMES, OUT, ROOT, check, number

PDF = ROOT / "data" / "raw" / "execution" / "CREB-4T-2023.pdf"
NAMES_2023 = {**NAMES, "38": "Artisanat et Métiers"}
COLUMNS = ["prevu_lf", "engage", "mandate", "paye"]
AMOUNT = r"(\d{1,3}(?: \d{3})*,\d)"


def table(text: str, title: str) -> tuple[list, list[float]]:
    # the title appears first in the table of contents, then above the table
    block = text[text.rindex(title):]
    end = re.search(rf"Total général\s+{AMOUNT}\s+{AMOUNT}\s+{AMOUNT}\s+{AMOUNT}", block)
    if end is None:
        raise ValueError(f"{title} : total introuvable")
    lines = re.findall(rf"^\s*(\d\d)[_-]\S+\s+{AMOUNT}\s+{AMOUNT}\s+{AMOUNT}\s+{AMOUNT}",
                       block[:end.start()], re.M)
    return lines, [number(v) for v in end.groups()]


def main() -> int:
    try:
        with pdfplumber.open(PDF) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        frames, totals = [], {}
        for title, nature in (("Tableau 11 :", "fonctionnement_hors_solde"),
                              ("Tableau 17 :", "investissement_interne")):
            lines, totals[nature] = table(text, title)
            data = pd.DataFrame(
                [[2023, NAMES_2023[code], nature, *map(number, values)] for code, *values in lines],
                columns=["annee", "institution_nom", "nature", *COLUMNS])
            check(nature, data[COLUMNS].sum().tolist(), totals[nature])
            frames.append(data)

        block = text[text.rindex("Tableau 5 :"):]
        block = block[:block.index("Source")]
        rows = {}
        for label in ("Intérêts de la dette", "Solde", "Fonctionnement hors solde"):
            found = re.search(rf"{label}\s+([\d ]+ ?,\d)\s+([\d ]+ ?,\d)\s+([\d ]+ ?,\d)", block)
            if found is None:
                raise ValueError(f"tableau 5 : {label} introuvable")
            rows[label] = [number(v) for v in found.groups()]
        check("fonctionnement (tableaux 5 et 11)", rows["Fonctionnement hors solde"],
              totals["fonctionnement_hors_solde"][:3])
    except (ValueError, KeyError) as error:
        print(f"ECHEC : {error}")
        return 1
    # table 5 gives no payments; only the ministry tables do
    categories = pd.DataFrame(
        [[2023, "Dépenses - Intérêts de la dette", *rows["Intérêts de la dette"], None],
         [2023, "Dépenses de solde", *rows["Solde"], None],
         [2023, "Dépenses de fonctionnement", *totals["fonctionnement_hors_solde"]],
         [2023, "Dépenses d'investissement", *totals["investissement_interne"]]],
        columns=["annee", "categorie", *COLUMNS])
    for name, data in (("categories", categories), ("ministeres", pd.concat(frames))):
        data.to_csv(OUT / f"execution_2023_{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
