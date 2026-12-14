"""Extract the 2026 customs tariff (rates per product code) from the DGD PDF.

Usage:  python extraction/extract_tarif.py
Output: data/processed/douanes_tarif_2026.csv (rates in percent, "ex" = exempt)
Exit code: 0 = OK, 1 = nothing written (too many rows cannot be aligned).

Codes whose duty or VAT rate cannot be located are skipped and counted in the output.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
PDF = ROOT / "data" / "raw" / "douanes" / "TARIF-DES-DOUANES-2026-MAJ-LFR.pdf"
OUT = ROOT / "data" / "processed" / "douanes_tarif_2026.csv"
CODE = re.compile(r"\d{4}\.\d{2} \d{2}")
RATE = re.compile(r"(\d+[%*]*|ex)", re.I)


def page_rows(page) -> tuple[list[list[str]], int]:
    """Rows of one page, read from word positions.

    Rates sit on the last line of a designation, so each code owns every line down to the next code.
    """
    tables = [t for t in page.find_tables() if (t.extract()[0][0] or "") == "TARIF N°"]
    if not tables:
        return [], 0
    cells = [c for c in tables[0].rows[0].cells if c]
    edges = [(c[0], c[2]) for c in cells]  # code, designation, unit, DD, VAT, DD APEi
    words = [w for w in page.extract_words() if tables[0].bbox[1] < w["top"] < tables[0].bbox[3]]

    def column(word):
        middle = (word["x0"] + word["x1"]) / 2
        return next((i for i, (a, b) in enumerate(edges) if a <= middle < b), None)

    by_column = [[w for w in words if column(w) == i] for i in range(6)]
    first = by_column[0]
    codes = [(w["top"], f"{w['text']} {n['text']}") for w, n in zip(first, first[1:])
             if abs(w["top"] - n["top"]) < 3 and CODE.fullmatch(f"{w['text']} {n['text']}")]
    # a code or heading in the first column ends the previous entry
    stops = sorted(w["top"] for w in first)
    rows, missing = [], 0
    for top, code in codes:
        end = next((t for t in stops if t > top + 3), page.height)
        inside = lambda w: top - 3 <= w["top"] < end - 3
        rates = [next((w for w in by_column[i] if inside(w)), None) for i in range(2, 6)]
        if not all(w and RATE.fullmatch(w["text"]) for w in rates[1:3]):
            missing += 1
            continue
        last = rates[1]["top"] + 3
        text = " ".join(w["text"] for w in by_column[1] if inside(w) and w["top"] <= last)
        text = re.sub(r"(?<=[^-\s])[\s-]*-{4,}[\s-]*$", "", text).strip()
        rows.append([code, text, *[w["text"] if w else "" for w in rates]])
    return rows, missing


def main() -> int:
    rows, rejected = [], 0
    with pdfplumber.open(PDF) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            found, missing = page_rows(page)
            rows += [[*row, number] for row in found]
            rejected += missing
    total = len(rows) + rejected
    print(f"{len(rows)} lignes extraites, {rejected} sans taux lisible sur {total}")
    if not total or rejected / total > 0.05:
        print("ECHEC : trop de lignes sans taux")
        return 1
    data = pd.DataFrame(rows, columns=["code_sh", "designation", "unite", "droit_douane",
                                       "tva", "droit_douane_apei", "page_pdf"])
    # the source prints a few entries twice on facing pages
    data = data.drop_duplicates(subset=list(data.columns[:-1]))
    data.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
