"""Load a finance-law table that was transcribed to CSV instead of read from the PDF.

Used when the PDF itself cannot be downloaded into the repository (2026 amending law:
the CNLEGIS server does not answer every client). The CSV holds the summary table
"TABLEAU DE REPARTITION PAR INSTITUTIONS ET MINISTERES" row by row, in thousands of
Ariary, with the same 9 amount columns as extract_lfi.py, the TOTAL rows included.
The same consistency checks are run (row arithmetic, section totals, grand total), so a
mistyped figure makes the import fail.

Usage:
    python extraction/import_transcription.py                 # every *_tableau_institutions.csv
    python extraction/import_transcription.py data/raw/lois_finances/LFR-2026_tableau_institutions.csv

Only the year of each file is replaced in lfi_* / lfr_* CSVs; other years are kept.
Once the PDF is in data/raw/lois_finances/, `python extraction/extract_lfi.py <pdf>` should give
the same amounts and can replace this import.

Exit code: 0 = OK, 1 = file unreadable (CSVs untouched), 2 = consistency check failed (CSVs untouched).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from extract_lfi import COLUMNS, NATURES, OUT_DIR, RAW_DIR, run_checks, write_csv, year_from_filename

# Where each transcription comes from: file name of the official PDF and page where the table starts.
SOURCES = {
    "LFR-2026_tableau_institutions.csv": ("L2026-004-VF.pdf", 42),
}


def load(path: Path) -> tuple[str, pd.DataFrame, pd.DataFrame]:
    if path.name not in SOURCES:
        raise ValueError(f"{path.name} : source inconnue, l'ajouter dans SOURCES")
    source, page = SOURCES[path.name]
    year = year_from_filename(path)
    wide = pd.read_csv(path, encoding="utf-8")
    missing = {"section", "institution", *COLUMNS} - set(wide.columns)
    if missing:
        raise ValueError(f"{path.name} : colonnes manquantes {sorted(missing)}")
    wide["is_total"] = wide["institution"].str.upper().str.startswith("TOTAL")
    wide.insert(0, "annee", year)
    wide.insert(1, "fichier_source", source)
    wide.insert(2, "page", page)
    checks = pd.DataFrame(run_checks(year, wide))
    tidy = wide[~wide["is_total"]].melt(
        id_vars=["annee", "fichier_source", "page", "section", "institution"],
        value_vars=NATURES, var_name="nature", value_name="montant_milliers_ariary",
    )
    tidy["categorie"] = tidy["nature"].map(
        lambda n: "investissement" if n.startswith("invest") else "fonctionnement"
    )
    kind = "lfr" if path.name.upper().startswith("LFR") else "lfi"
    return kind, tidy, checks


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csvs", nargs="*", type=Path)
    args = parser.parse_args(argv)
    paths = args.csvs or sorted(RAW_DIR.glob("*_tableau_institutions.csv"))

    loaded = []
    for path in paths:
        try:
            kind, tidy, checks = load(path)
        except (OSError, ValueError) as err:
            print(f"[ERREUR] {path.name}: {err}", file=sys.stderr)
            return 1
        failed = checks[~checks["ok"]]
        total = tidy["montant_milliers_ariary"].sum()
        print(f"{path.name}: {tidy['institution'].nunique()} lignes, total {total:,.0f} kAr, "
              f"{len(checks)} controles -> {'OK' if failed.empty else f'{len(failed)} en echec'}"
              .replace(",", " "))
        for _, f in failed.iterrows():
            print(f"    - {f['controle']} [{f['detail']}] attendu {f['attendu']}, calcule {f['calcule']}")
        if not failed.empty:
            return 2
        loaded.append((kind, tidy, checks))

    for kind, tidy, checks in loaded:
        write_csv(tidy, OUT_DIR / f"{kind}_depenses_institutions.csv", merge=True)
        write_csv(checks, OUT_DIR / f"{kind}_controles.csv", merge=True)
        print(f"-> {OUT_DIR / f'{kind}_depenses_institutions.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
