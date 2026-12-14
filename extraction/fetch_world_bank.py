"""Download Madagascar context indicators from the World Bank API (no key needed).

Usage:
    python extraction/fetch_world_bank.py [--start 2015] [--end 2026]

Output: data/raw/contexte/world_bank_mdg.csv
    one row per year x indicator; years the World Bank has not published yet are absent.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "contexte" / "world_bank_mdg.csv"
API = "https://api.worldbank.org/v2/country/MDG/indicator/{code}?format=json&date={start}:{end}&per_page=100"

INDICATORS = {
    "NY.GDP.MKTP.CN": "pib_courant_ariary",
    "SP.POP.TOTL": "population",
    "FP.CPI.TOTL": "ipc_base_2010",
    "FP.CPI.TOTL.ZG": "inflation_pct",
    "NY.GDP.DEFL.ZS": "deflateur_pib",
    "PA.NUS.FCRF": "taux_change_mga_usd",
}


def fetch(code: str, start: int, end: int, retries: int = 5) -> list[dict] | None:
    """Records for one indicator; [] if the World Bank has no data, None if the API failed."""
    url = API.format(code=code, start=start, end=end)
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "budget-dashboard/1.0"})
            with urllib.request.urlopen(req, timeout=90) as resp:
                payload = json.load(resp)
            if len(payload) < 2 or payload[1] is None:
                return []  # indicator exists but no data for these years
            return payload[1]
        except (OSError, ValueError) as err:
            print(f"  essai {attempt}/{retries} {code}: {err}", file=sys.stderr)
            if attempt < retries:
                time.sleep(5 * attempt)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--start", type=int, default=2015)
    parser.add_argument("--end", type=int, default=date.today().year)
    args = parser.parse_args(argv)

    rows, failed = [], []
    for code, name in INDICATORS.items():
        result = fetch(code, args.start, args.end)
        if result is None:
            failed.append(code)
            continue
        records = [r for r in result if r.get("value") is not None]
        years = sorted(int(r["date"]) for r in records)
        span = f"{years[0]}-{years[-1]}" if years else "aucune donnee"
        print(f"{code:16} {name:22} {len(records):2} annees ({span})")
        for r in records:
            rows.append({
                "annee": int(r["date"]),
                "indicateur": name,
                "code_banque_mondiale": code,
                "valeur": r["value"],
                "date_extraction": date.today().isoformat(),
            })

    if failed:
        # Never overwrite a good file with a partial download.
        print(f"[ERREUR] API indisponible pour {', '.join(failed)} : fichier non modifie, relancer plus tard.",
              file=sys.stderr)
        return 1
    if not rows:
        print("Aucune donnee recue.", file=sys.stderr)
        return 1
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda r: (r["indicateur"], r["annee"])))
    print(f"-> {OUT} ({len(rows)} lignes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
