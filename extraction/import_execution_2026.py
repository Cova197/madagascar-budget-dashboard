"""Load Q1 2026 execution figures from the transcription of the Q1 2026 report (CREB 1T 2026).

The report PDF (dgbf.mg, rubrique Transparence) could not be downloaded into the repository, so
its tables were transcribed to data/raw/execution/CREB-1T-2026_tableaux.csv, Total rows included:
    table 6    budget general by category, excluding order operations
    table 12   operating spending excluding pay, by institution
    table 16   internally financed investment, by institution
All amounts are billions of Ariary, as of 31 March 2026, compared with the initial law (LFI 2026).

Usage:  python extraction/import_execution_2026.py
Outputs (data/processed/):
    execution_2026_categories.csv
    execution_2026_ministeres.csv
Exit code: 0 = OK, 1 = nothing written (sums differ from printed totals).

The investment line of table 6 (8 902,0) counts externally financed projects, whose execution the
report does not follow: as for 2023 and 2024, the category kept here is internal investment (table 16).
Payments ("payé") are not published in this report.
"""

from __future__ import annotations

import sys

import pandas as pd

from extract_execution import NAMES, OUT, ROOT, check

SOURCE = ROOT / "data" / "raw" / "execution" / "CREB-1T-2026_tableaux.csv"
NAMES_2026 = {
    **NAMES,
    "10": "Refondation",
    "34": "Industrialisation et Secteur privé",
    "36": "Commerce et Consommation",
    "48": "Agriculture et Élevage",
    "69": "Aménagement du territoire",
}
VALUES = ["prevu_lf", "engage", "mandate"]


def main() -> int:
    data = pd.read_csv(SOURCE, dtype={"code": str}, encoding="utf-8")
    totals = data[data["departement"] == "Total général"].set_index("tableau")
    rows = data[data["departement"] != "Total général"]
    try:
        for table, part in rows.groupby("tableau"):
            check(f"tableau {table}", part[VALUES].sum().tolist(), totals.loc[table, VALUES].tolist())
    except ValueError as error:
        print(f"ECHEC : {error}")
        return 1

    categories = rows[(rows["tableau"] == 6) & ~rows["departement"].str.contains("investissement")]
    internal = totals.loc[16]
    categories = pd.concat([
        categories[["departement", *VALUES]],
        pd.DataFrame([["Dépenses d'investissement", *internal[VALUES]]], columns=["departement", *VALUES]),
    ]).rename(columns={"departement": "categorie"})
    categories.insert(0, "annee", 2026)

    ministries = rows[rows["tableau"].isin([12, 16])].copy()
    ministries["institution_nom"] = ministries["code"].map(NAMES_2026)
    if ministries["institution_nom"].isna().any():
        print(f"ECHEC : codes sans nom {sorted(ministries.loc[ministries['institution_nom'].isna(), 'code'])}")
        return 1
    ministries.insert(0, "annee", 2026)
    ministries = ministries[["annee", "institution_nom", "nature", *VALUES]]

    for name, frame in (("categories", categories), ("ministeres", ministries)):
        frame.to_csv(OUT / f"execution_2026_{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
        print(f"-> {OUT / f'execution_2026_{name}.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
