"""Load mid-2025 execution figures from the transcription of the Q2 2025 report (CREB 2T 2025).

The report PDF (dgbf.mg, rubrique Transparence, file CREB-2T-2025.pdf on Google Drive) could not
be downloaded into the repository, so its tables were transcribed to
data/raw/execution/CREB-2T-2025_tableaux.csv, Total rows included:
    table 6    budget general by category, excluding order operations (page 11)
    table 12   operating spending excluding pay, by institution (pages 14-15)
    table 16   internally financed investment, by institution (page 21)
All amounts are billions of Ariary, as of 30 June 2025, compared with the initial law (LFI 2025).
Table 16's header says "milliers d'Ariary", but its rows add up to table 6 in billions: the
header is a typo in the report.

Usage:  python extraction/import_execution_2025.py
Outputs (data/processed/):
    execution_2025_categories.csv
    execution_2025_ministeres.csv
Exit code: 0 = OK, 1 = nothing written (sums differ from printed totals).

As for 2026, the investment category kept here is internal investment (table 16), since the
report does not follow externally financed projects. This report gives the initial law, the
modified appropriations and commitments ("engagé") only: neither "mandaté" nor "payé".
"""

from __future__ import annotations

import sys

import pandas as pd

from extract_execution import NAMES, OUT, ROOT, check

SOURCE = ROOT / "data" / "raw" / "execution" / "CREB-2T-2025_tableaux.csv"
NAMES_2025 = {
    **NAMES,
    "39": "Industrialisation et Commerce",
    "45": "Souveraineté alimentaire",
    "68": "Décentralisation et Aménagement du territoire",
}
CHECKED = ["prevu_lf", "modifie", "engage"]
VALUES = ["prevu_lf", "engage"]


def main() -> int:
    data = pd.read_csv(SOURCE, dtype={"code": str}, encoding="utf-8")
    totals = data[data["departement"] == "Total général"].set_index("tableau")
    rows = data[data["departement"] != "Total général"]
    try:
        for table, part in rows.groupby("tableau"):
            check(f"tableau {table}", part[CHECKED].sum().tolist(), totals.loc[table, CHECKED].tolist())
        # Table 6 operating and investment spending must match tables 12 and 16.
        category = rows[rows["tableau"] == 6].set_index("departement")
        check("tableau 6 / tableau 12", category.loc["Dépenses de fonctionnement", CHECKED].tolist(),
              totals.loc[12, CHECKED].tolist())
        check("tableau 6 / tableau 16 (engagé)", [float(category.loc["Dépenses d'investissement", "engage"])],
              [float(totals.loc[16, "engage"])])
    except ValueError as error:
        print(f"ECHEC : {error}")
        return 1

    categories = rows[(rows["tableau"] == 6) & ~rows["departement"].str.contains("investissement")]
    internal = totals.loc[16]
    categories = pd.concat([
        categories[["departement", *VALUES]],
        pd.DataFrame([["Dépenses d'investissement", *internal[VALUES]]], columns=["departement", *VALUES]),
    ]).rename(columns={"departement": "categorie"})
    categories.insert(0, "annee", 2025)

    ministries = rows[rows["tableau"].isin([12, 16])].copy()
    ministries["institution_nom"] = ministries["code"].map(NAMES_2025)
    if ministries["institution_nom"].isna().any():
        print(f"ECHEC : codes sans nom {sorted(ministries.loc[ministries['institution_nom'].isna(), 'code'])}")
        return 1
    ministries.insert(0, "annee", 2025)
    ministries = ministries[["annee", "institution_nom", "nature", *VALUES]]

    for name, frame in (("categories", categories), ("ministeres", ministries)):
        frame.to_csv(OUT / f"execution_2025_{name}.csv", index=False, encoding="utf-8", lineterminator="\n")
        print(f"-> {OUT / f'execution_2025_{name}.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
