"""Build dashboard/index.html (one self-contained file, no server needed) from the CSVs.

Usage:  python dashboard/build.py
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NATURES = ["solde", "indemnites", "biens_services", "transferts", "invest_interne", "invest_externe"]


def load_rows(filename: str) -> tuple[pd.DataFrame, list[dict]]:
    lines = pd.read_csv(ROOT / "data" / "processed" / filename)
    lines = lines[lines["section"] != "operations_ordre"].copy()
    lines["label"] = lines["institution"].str.upper().str.strip()
    mapping = pd.read_csv(ROOT / "dbt" / "seeds" / "institution_mapping.csv")
    merged = lines.merge(mapping, left_on="label", right_on="libelle_source", how="left", validate="m:1")
    missing = sorted(merged.loc[merged["institution_id"].isna(), "label"].unique())
    if missing:
        raise SystemExit(f"Libelles absents de institution_mapping.csv : {missing}")

    merged["ariary"] = merged["montant_milliers_ariary"] * 1000
    wide = merged.pivot_table(
        index=["annee", "institution_nom", "secteur"], columns="nature",
        values="ariary", aggfunc="sum", fill_value=0,
    ).reset_index()
    rows = [
        {"year": int(r.annee), "name": r.institution_nom, "sector": r.secteur,
         **{n: int(getattr(r, n)) for n in NATURES},
         "total": int(sum(getattr(r, n) for n in NATURES))}
        for r in wide.itertuples()
    ]
    return lines, rows


def rows_years(rows: list[dict]) -> list[int]:
    return sorted({r["year"] for r in rows})


def world_bank_context() -> pd.DataFrame:
    """World Bank context by year; years after the last World Bank year are IMF projections.

    Population follows the IMF growth rate, CPI the IMF inflation forecast, and nominal GDP grows
    with real growth and that inflation (an approximation of the GDP deflator).
    """
    wb = pd.read_csv(ROOT / "data" / "raw" / "contexte" / "world_bank_mdg.csv")
    wb = wb.pivot(index="annee", columns="indicateur", values="valeur")
    wb["projection"] = False
    imf = pd.read_csv(ROOT / "data" / "raw" / "contexte" / "fmi_weo_projections.csv")
    imf = imf.pivot(index="annee", columns="indicateur", values="valeur")
    for year in sorted(y for y in imf.index if y > wb.index.max()):
        if year - 1 not in wb.index or year - 1 not in imf.index:
            continue
        last, prices = wb.loc[year - 1], 1 + imf.loc[year, "inflation_pct"] / 100
        wb.loc[year] = {
            "population": last["population"] * imf.loc[year, "population_millions"]
            / imf.loc[year - 1, "population_millions"],
            "ipc_base_2010": last["ipc_base_2010"] * prices,
            "pib_courant_ariary": last["pib_courant_ariary"] * prices
            * (1 + imf.loc[year, "croissance_reelle_pct"] / 100),
            "projection": True,
        }
    return wb


def records(filename: str) -> list[dict]:
    data = pd.read_csv(ROOT / "data" / "processed" / filename)
    return data.astype(object).where(data.notna(), None).to_dict("records")


def build_data() -> dict:
    lines, rows = load_rows("lfi_depenses_institutions.csv")
    _, revised = load_rows("lfr_depenses_institutions.csv")

    # A year voted only through an amending law (initial law not published yet) is shown from it.
    initial_years = set(rows_years(rows))
    revised_only = sorted(set(rows_years(revised)) - initial_years)
    rows += [r for r in revised if r["year"] in revised_only]

    wb = world_bank_context()
    context = {
        year: {
            "population": float(wb.loc[year, "population"]),
            "ipc": float(wb.loc[year, "ipc_base_2010"]),
            "gdp": float(wb.loc[year, "pib_courant_ariary"]),
            "estimate": bool(wb.loc[year, "projection"]),
            "draft": bool(lines.loc[lines["annee"] == year, "fichier_source"].str.contains("projet").any()),
            "revised_only": year in revised_only,
        }
        for year in sorted(initial_years | set(revised_only))
    }
    communes = pd.read_csv(ROOT / "data" / "processed" / "lfi_subventions_communes.csv")
    columns = ["region", "district", "commune", "fonctionnement", "centres_sante",
               "etat_civil", "ecoles_primaires"]
    execution = {
        year: {name: records(f"execution_{year}_{name}.csv") for name in ("categories", "ministeres")}
        for year in (2023, 2024, 2025, 2026)
    }
    macro = {
        "gdp": records("macro_gdp.csv"),
        "population": records("macro_population.csv"),
        "inflation": records("macro_inflation.csv"),
        "fiscalite": records("macro_fiscalite.csv"),
        "commerce": records("macro_commerce.csv"),
        "dette": records("macro_dette.csv"),
        "taux_change": records("macro_taux_change.csv"),
        "compte_courant": records("macro_compte_courant.csv"),
        "ide": records("macro_ide.csv"),
    }
    return {"context": context, "rows": rows, "revised": revised, "execution": execution,
            "customs": records("douanes_recettes.csv"),
            "communes": communes[columns].values.tolist(),
            "macro": macro}


def main() -> None:
    template = (ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    data = json.dumps(build_data(), ensure_ascii=False).replace("</", "<\\/")
    out = ROOT / "dashboard" / "index.html"
    out.write_text(template.replace("/*DATA*/", data), encoding="utf-8", newline="\n")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
