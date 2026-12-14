"""Extract annex 16 of the 2025 finance law: subsidies allocated to each commune.

Usage:  python extraction/extract_communes.py
Output: data/processed/lfi_subventions_communes.csv (amounts in thousands of Ariary).
Exit code: 0 = OK, 1 = nothing written (table unreadable or column sums differ from printed totals).

These are budgeted amounts, not proof of payment.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "raw" / "lois_finances" / "LFI-2025_volume2.pdf"
OUT = ROOT / "data" / "processed" / "lfi_subventions_communes.csv"
AMOUNTS = ["fonctionnement", "centres_sante", "etat_civil", "ecoles_primaires"]


def clean(cell: str | None) -> str:
    return " ".join((cell or "").split())


def number(cell: str) -> int:
    text = clean(cell).replace(" ", "")
    if text in ("", "-"):
        return 0
    if not re.fullmatch(r"\d+", text):
        raise ValueError(f"montant illisible : {cell!r}")
    return int(text)


def extract() -> tuple[pd.DataFrame, list[int]]:
    rows, printed, inside = [], None, False
    with pdfplumber.open(PDF) as pdf:
        for index, page in enumerate(pdf.pages):
            tables = page.extract_tables()
            annex = [t for t in tables if t and len(t[0]) == 7 and clean(t[0][2]) == "COMMUNES"]
            if not annex:
                if inside:
                    break
                continue
            inside = True
            for table in annex:
                for row in table[1:]:
                    if "TOTAL" in [clean(c) for c in row[:3]]:
                        printed = [number(c) for c in row[3:]]
                        continue
                    region, district, commune = (clean(c) for c in row[:3])
                    if not (region and district and commune):
                        raise ValueError(f"page {index + 1} : ligne incomplete {row}")
                    rows.append([region, district, commune, *map(number, row[3:]), index + 1])
    if printed is None:
        raise ValueError("ligne TOTAL introuvable")
    return pd.DataFrame(rows, columns=["region", "district", "commune", *AMOUNTS, "page"]), printed


def main() -> int:
    try:
        data, printed = extract()
    except ValueError as error:
        print(f"ECHEC : {error}")
        return 1
    computed = [int(data[c].sum()) for c in AMOUNTS]
    for name, got, expected in zip(AMOUNTS, computed, printed):
        print(f"{name:18} extrait={got:>12,} imprime={expected:>12,} ecart={got - expected}")
    if any(abs(a - b) > 1 for a, b in zip(computed, printed)):
        print("ECHEC : les sommes ne correspondent pas, rien n'est ecrit.")
        return 1
    data.insert(0, "annee", 2025)
    data.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(f"{len(data)} communes -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
