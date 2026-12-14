"""Load the extracted CSV files into BigQuery (raw layer read by dbt).

Prerequisites:
    gcloud auth application-default login
    set GCP_PROJECT_ID=<your-project-id>       (PowerShell: $env:GCP_PROJECT_ID = "...")

Usage:
    python extraction/load_bigquery.py

Each CSV in data/processed/ replaces its table in the dataset `mg_budget_raw`.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from google.cloud import bigquery

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
DATASET = os.environ.get("BQ_RAW_DATASET", "mg_budget_raw")
LOCATION = os.environ.get("BQ_LOCATION", "EU")

TABLES = {
    "lfi_depenses_institutions": [
        bigquery.SchemaField("annee", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("fichier_source", "STRING"),
        bigquery.SchemaField("page", "INT64"),
        bigquery.SchemaField("section", "STRING"),
        bigquery.SchemaField("institution", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("nature", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("montant_milliers_ariary", "INT64"),
        bigquery.SchemaField("categorie", "STRING"),
    ],
    "lfi_controles": [
        bigquery.SchemaField("annee", "INT64"),
        bigquery.SchemaField("controle", "STRING"),
        bigquery.SchemaField("detail", "STRING"),
        bigquery.SchemaField("attendu", "INT64"),
        bigquery.SchemaField("calcule", "INT64"),
        bigquery.SchemaField("ecart", "INT64"),
        bigquery.SchemaField("ok", "BOOL"),
        bigquery.SchemaField("arrondi", "BOOL"),
    ],
    "wb_contexte": [
        bigquery.SchemaField("annee", "INT64", mode="REQUIRED"),
        bigquery.SchemaField("indicateur", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("code_banque_mondiale", "STRING"),
        bigquery.SchemaField("valeur", "FLOAT64"),
        bigquery.SchemaField("date_extraction", "DATE"),
    ],
}

# CSV file feeding each table (default: data/processed/<table>.csv).
CSV_PATHS = {
    "wb_contexte": ROOT / "data" / "raw" / "contexte" / "world_bank_mdg.csv",
}


def main() -> int:
    project = os.environ.get("GCP_PROJECT_ID")
    if not project:
        print("Set GCP_PROJECT_ID first (your Google Cloud project id).", file=sys.stderr)
        return 1

    client = bigquery.Client(project=project, location=LOCATION)
    dataset = bigquery.Dataset(f"{project}.{DATASET}")
    dataset.location = LOCATION
    client.create_dataset(dataset, exists_ok=True)

    for table, schema in TABLES.items():
        csv_path = CSV_PATHS.get(table, PROCESSED / f"{table}.csv")
        if not csv_path.exists():
            print(f"[skip] {csv_path.name} not found: run the extraction scripts first")
            continue
        job_config = bigquery.LoadJobConfig(
            source_format=bigquery.SourceFormat.CSV,
            skip_leading_rows=1,
            schema=schema,
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
        )
        with csv_path.open("rb") as f:
            job = client.load_table_from_file(f, f"{project}.{DATASET}.{table}", job_config=job_config)
        job.result()
        print(f"{project}.{DATASET}.{table}: {client.get_table(job.destination).num_rows} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
