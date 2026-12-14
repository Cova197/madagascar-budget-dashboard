"""Extract customs revenue 2005-2025 from the DGD spreadsheet (billions of Ariary).

Usage:  python extraction/extract_recettes_douanes.py
Output: data/processed/douanes_recettes.csv
Exit code: 0 = OK, 1 = nothing written (rows missing or sums differ from printed totals).
"""

from __future__ import annotations

import sys
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
XLSX = ROOT / "data" / "raw" / "douanes" / "EVOREC_2005_decembre_2025.xlsx"
OUT = ROOT / "data" / "processed" / "douanes_recettes.csv"

# start of the printed label -> column name
ROWS = {
    "Droit des Douanes": "droit_de_douane", "TVA Import": "tva_import", "Autres Taxes": "autres_taxes",
    "Droit de Sortie": "droit_de_sortie", "Taxe sur les produits pétroliers": "taxe_petroliers",
    "TVA sur les produits pétroliers": "tva_petroliers", "Recettes totales DGD": "total_douanes",
    "Recettes fiscales totales": "total_recettes_fiscales",
}


def main() -> int:
    sheet = openpyxl.load_workbook(XLSX, data_only=True).worksheets[0]
    lines = [list(r) for r in sheet.iter_rows(values_only=True)]
    years = next(r for r in lines if r[0] == "NATURE DE DTI")[1:]
    data = pd.DataFrame({"annee": [int(y) for y in years]})
    for start, column in ROWS.items():
        found = [r for r in lines if str(r[0]).startswith(start)]
        if len(found) != 1:
            print(f"ECHEC : ligne introuvable : {start}")
            return 1
        data[column] = [round(v or 0, 3) for v in found[0][1:]]
    parts = data.loc[:, "droit_de_douane":"tva_petroliers"].sum(axis=1)
    bad = data[(parts - data["total_douanes"]).abs() > 0.5]
    if len(bad):
        print(f"ECHEC : la somme des lignes differe du total : {bad['annee'].tolist()}")
        return 1
    data.to_csv(OUT, index=False, encoding="utf-8", lineterminator="\n")
    print(data.tail(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
