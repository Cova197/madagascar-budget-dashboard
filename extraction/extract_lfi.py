"""Extract the spending table by institution from Madagascar's Finance Laws (LFI).

Each finance law contains, around Article 6, a table "TABLEAU DE REPARTITION PAR
INSTITUTIONS ET MINISTERES" (amounts in thousands of Ariary) with 9 amount columns:

    SOLDE | Indemnites | Biens et services | Transferts | S/Total fonctionnement
          | Externe | Interne | S/Total investissement | TOTAL

The table is drawn with cell borders, so pdfplumber.extract_tables() rebuilds it
reliably even when the raw text layer is out of order.

Usage:
    python extraction/extract_lfi.py                       # every LFI-*.pdf and LFR-*.pdf in data/raw/lois_finances
    python extraction/extract_lfi.py path/to/LFI-2025_loi.pdf

Outputs (data/processed/):
    lfi_depenses_institutions.csv   tidy table: one row per year x institution x nature
    lfi_controles.csv               result of every consistency check

Amending laws (LFR-*.pdf) go to separate lfr_*.csv files: they restate the whole year and
must never be added to the initial budget.

Passing PDF paths updates only their years and keeps the other years already in the CSVs.
If any PDF cannot be extracted, nothing is written.

Exit code: 0 = OK, 1 = extraction failed (CSVs untouched), 2 = consistency check failed.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "lois_finances"
OUT_DIR = ROOT / "data" / "processed"

# The 9 amount columns, in the order they appear in every year's table.
COLUMNS = [
    "solde",
    "indemnites",
    "biens_services",
    "transferts",
    "st_fonctionnement",
    "invest_externe",
    "invest_interne",
    "st_investissement",
    "total",
]
# Base natures kept in the tidy output; subtotals are rebuilt downstream (dbt).
NATURES = ["solde", "indemnites", "biens_services", "transferts", "invest_externe", "invest_interne"]

ROUNDING_TOLERANCE = 1  # thousand Ariary

AMOUNT_RE = re.compile(r"^-?\d{1,3}( \d{3})*$")
HEADER_SECTIONS = {
    "INSTITUTIONS / MINISTERES": "pouvoirs_publics_ministeres",
    "ORGANES CONSTITUTIONNELS": "organes_constitutionnels",
    "OPERATIONS D'ORDRE": "operations_ordre",
}


def clean_label(text: str | None) -> str:
    """Join wrapped lines and repair the apostrophe the PDF fonts lose."""
    if not text:
        return ""
    text = text.replace("\n", " ").replace("�", "'").replace("’", "'")
    return re.sub(r"\s+", " ", text).strip()


def parse_amount(cell: str | None) -> int | None:
    if cell is None:
        return None
    cell = cell.strip()
    if not AMOUNT_RE.match(cell):
        return None
    return int(cell.replace(" ", ""))


def year_from_filename(path: Path) -> int:
    match = re.search(r"(20\d{2})", path.name)
    if not match:
        raise ValueError(f"No year in file name: {path.name}")
    return int(match.group(1))


def find_start_page(pdf: pdfplumber.PDF) -> int:
    """Index of the first page whose table header is 'INSTITUTIONS / MINISTERES' with SOLDE."""
    for i, page in enumerate(pdf.pages):
        text = (page.extract_text() or "").upper()
        if "INSTITUTIONS / MINISTERES" in text and "SOLDE" in text:
            return i
    raise ValueError("Summary table 'INSTITUTIONS / MINISTERES' not found")


def extract_rows(pdf_path: Path) -> list[dict]:
    """Return one dict per table row that carries a label and the 9 amounts."""
    rows: list[dict] = []
    with pdfplumber.open(pdf_path) as pdf:
        start = find_start_page(pdf)
        section = "pouvoirs_publics_ministeres"
        for page_index in range(start, min(start + 4, len(pdf.pages))):
            for table in pdf.pages[page_index].extract_tables():
                last_row: dict | None = None  # continuation lines only extend rows of the same table
                for raw in table:
                    # A long name can be split over several cells, and over the following
                    # row(s) that carry no amount: keep every non-amount text cell.
                    label = clean_label(" ".join(
                        c for c in raw if c and c.strip() and parse_amount(c) is None
                    ))
                    upper = label.upper()
                    for header, name in HEADER_SECTIONS.items():
                        if upper.startswith(header):
                            section = name
                    amounts = [a for a in (parse_amount(c) for c in raw) if a is not None]
                    if not amounts and label and last_row is not None:
                        last_row["institution"] = f"{last_row['institution']} {label}"
                        continue
                    if len(amounts) != len(COLUMNS) or not label:
                        continue
                    if upper.startswith("HAUTE COUR DE JUSTICE"):
                        row_section = "haute_cour_justice"
                    elif upper.startswith("TOTAL HORS") or upper == "TOTAL GENERAL":
                        row_section = "ensemble"
                    else:
                        row_section = section
                    rows.append(
                        {
                            "page": page_index + 1,
                            "section": row_section,
                            "is_total": upper.startswith("TOTAL"),
                            "institution": label,
                            **dict(zip(COLUMNS, amounts)),
                        }
                    )
                    last_row = rows[-1]
                    if upper == "TOTAL GENERAL":
                        return rows
    raise ValueError(f"'TOTAL GENERAL' row not found in {pdf_path.name}")


def run_checks(year: int, wide: pd.DataFrame) -> list[dict]:
    """Row arithmetic, section totals and grand totals. Returns one record per check."""
    checks: list[dict] = []

    def record(name: str, expected: int, actual: int, detail: str = "") -> None:
        checks.append(
            {
                "annee": year,
                "controle": name,
                "detail": detail,
                "attendu": expected,
                "calcule": actual,
                "ecart": actual - expected,
                # Source tables are rounded to the thousand Ariary: a gap of 1 is a
                # rounding artefact of the PDF itself, kept visible in `arrondi`.
                "ok": abs(actual - expected) <= ROUNDING_TOLERANCE,
                "arrondi": 0 < abs(actual - expected) <= ROUNDING_TOLERANCE,
            }
        )

    for _, r in wide.iterrows():
        tag = r["institution"]
        record("ligne_st_fonctionnement", r["st_fonctionnement"],
               r["indemnites"] + r["biens_services"] + r["transferts"], tag)
        record("ligne_st_investissement", r["st_investissement"],
               r["invest_externe"] + r["invest_interne"], tag)
        record("ligne_total", r["total"],
               r["solde"] + r["st_fonctionnement"] + r["st_investissement"], tag)

    details = wide[~wide["is_total"]]
    for section in ["pouvoirs_publics_ministeres", "organes_constitutionnels", "operations_ordre"]:
        totals = wide[wide["is_total"] & (wide["section"] == section)]
        if totals.empty:
            continue
        record("section_total", int(totals.iloc[0]["total"]),
               int(details.loc[details["section"] == section, "total"].sum()), section)

    grand = wide[wide["institution"].str.upper() == "TOTAL GENERAL"]
    if not grand.empty:
        for col in COLUMNS:
            record("total_general", int(grand.iloc[0][col]), int(details[col].sum()), col)
    return checks


def process(pdf_path: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    year = year_from_filename(pdf_path)
    wide = pd.DataFrame(extract_rows(pdf_path))
    wide.insert(0, "annee", year)
    wide.insert(1, "fichier_source", pdf_path.name)
    checks = pd.DataFrame(run_checks(year, wide))

    tidy = wide[~wide["is_total"]].melt(
        id_vars=["annee", "fichier_source", "page", "section", "institution"],
        value_vars=NATURES,
        var_name="nature",
        value_name="montant_milliers_ariary",
    )
    tidy["categorie"] = tidy["nature"].map(
        lambda n: "investissement" if n.startswith("invest") else "fonctionnement"
    )
    return tidy, checks


def write_csv(new: pd.DataFrame, path: Path, merge: bool) -> None:
    """Write `new`; with `merge`, keep the rows of the years that were not re-extracted."""
    if merge and path.exists():
        old = pd.read_csv(path, encoding="utf-8")
        new = pd.concat([old[~old["annee"].isin(new["annee"])], new])
        new = new.sort_values("annee", kind="stable")
    new.to_csv(path, index=False, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("pdfs", nargs="*", type=Path, help="LFI PDF files (default: all in data/raw)")
    args = parser.parse_args(argv)

    pdfs = args.pdfs or sorted(p for p in RAW_DIR.glob("LF[IR]-*.pdf") if "tome" not in p.name
                               and "volume" not in p.name)
    if not pdfs:
        print(f"No LFI PDF found in {RAW_DIR}", file=sys.stderr)
        return 1

    results: dict[str, tuple[list, list]] = {}  # "lfi" / "lfr" -> (tidy tables, checks)
    errors = []
    for pdf_path in pdfs:
        try:
            tidy, checks = process(pdf_path)
        except ValueError as err:
            print(f"[ERREUR] {pdf_path.name}: {err}", file=sys.stderr)
            errors.append(pdf_path.name)
            continue
        failed = checks[~checks["ok"]]
        n_inst = tidy["institution"].nunique()
        total = tidy["montant_milliers_ariary"].sum()
        status = "OK" if failed.empty else f"{len(failed)} controle(s) en echec"
        n_rounding = int(checks["arrondi"].sum())
        if n_rounding:
            status += f" ({n_rounding} ecart(s) d'arrondi de 1 kAr dans la source)"
        print(f"{pdf_path.name}: {n_inst} institutions, total {total:,.0f} kAr, "
              f"{len(checks)} controles -> {status}".replace(",", " "))
        for _, f in failed.iterrows():
            print(f"    - {f['controle']} [{f['detail']}] attendu {f['attendu']}, "
                  f"calcule {f['calcule']} (ecart {f['ecart']})")
        kind = "lfr" if pdf_path.name.upper().startswith("LFR") else "lfi"
        tables, records = results.setdefault(kind, ([], []))
        tables.append(tidy)
        records.append(checks)

    if errors:
        # A missing year must not go unnoticed, and good files are never replaced by partial ones.
        print(f"[ERREUR] {len(errors)} PDF non extrait(s) : CSV non modifies.", file=sys.stderr)
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    partial = bool(args.pdfs)
    all_ok = True
    for kind, (tables, records) in results.items():
        data_path = OUT_DIR / f"{kind}_depenses_institutions.csv"
        write_csv(pd.concat(tables), data_path, merge=partial)
        write_csv(pd.concat(records), OUT_DIR / f"{kind}_controles.csv", merge=partial)
        all_ok = all_ok and all(c["ok"].all() for c in records)
        print(f"-> {data_path}")
    return 0 if all_ok else 2


if __name__ == "__main__":
    sys.exit(main())
