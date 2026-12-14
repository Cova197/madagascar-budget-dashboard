# Where does Madagascar's public money go?

> 🚧 Work in progress. **Dashboard (in French):** https://cova197.github.io/madagascar-budget-dashboard/

An end-to-end data project turning Madagascar's annual Finance Laws (*Lois de finances*), published as PDFs, into an easy-to-read dashboard.

**Years covered so far: 2021, 2022 (bill submitted to Parliament, not the voted law), 2024 and 2025.**

## Execution (2023-2024)

`python extraction/extract_execution.py` reads the Q4 2024 execution report (`data/raw/execution/`): committed and ordered-for-payment amounts by category and institution, in billions of Ariary. Externally financed investment is not covered.

`python extraction/extract_execution_2023.py` does the same for 2023 (forecasts are those of the initial law) and adds actual payments, which that report publishes for operating and internally financed investment spending.

## Customs

- `python extraction/extract_recettes_douanes.py`: customs revenue 2005-2025, checked against printed totals (`douanes_recettes.csv`, billions of Ariary).
- `python extraction/extract_tarif.py`: rates per product code from the 2026 tariff after the amending law (`douanes_tarif_2026.csv`). A label such as "Autres" only makes sense with its parent heading, which is not extracted.
- Source files, including the December 2024 customs report and the customs code, are in `data/raw/douanes/`.

## Communes (2025)

`python extraction/extract_communes.py` reads annex 16 of the 2025 finance law (volume 2): budgeted subsidies for 1,695 communes, written to `data/processed/lfi_subventions_communes.csv` (thousands of Ariary). Column sums match the printed totals. These are allocations, not proof of payment.

## Key figures
| | 2021 | 2022 (bill) | 2024 | 2025 |
|---|---|---|---|---|
| Total spending, billion Ariary | 10,189 | 11,152 | 14,775 | 14,416 |
| Share of investment financed externally | 61% | 63% | 69% | 71% |

Initial budget appropriations in current Ariary (not adjusted for inflation), excluding accounting entries (*opérations d'ordre*). Every extracted total is checked against the totals printed in the law. The 2024 budget was later cut to 11,404 billion by an amending law (LFR); the web dashboard shows both. The dbt models and Looker Studio use initial budgets only.

## Questions addressed
1. How much does the State spend in total, per capita and as a share of GDP?
2. Which ministries receive the most, and how have their shares changed?
3. How is spending split between operating costs and investment?
4. After inflation, did education and health budgets really grow?

## Coming next
- Finance Laws for 2019, 2020, 2023 and 2026
- Revenue: taxes, customs, grants, borrowing
- Screenshots of the dashboard

## Stack
```
Finance Law PDFs ─► Python (pdfplumber) ───────────► raw CSV
World Bank API ───► Python ──────────────────────────┘
                              │
                     BigQuery (sandbox)
                              │
            dbt: staging ─► intermediate ─► marts (+ tests)
                              │
           Looker Studio + static web page
```

## Repository structure
| Folder | Content |
|---|---|
| `data/raw/lois_finances/` | Original Finance Law PDFs |
| `data/raw/contexte/` | GDP, population, CPI, exchange rates |
| `data/processed/` | Clean CSV extracted from the PDFs |
| `extraction/` | Python extraction & download scripts |
| `dbt/` | dbt project (models, tests, docs) |
| `dashboard/` | Dashboard link, screenshots |
| `docs/` | Sources and Looker Studio build guide |

## Run the extraction
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python extraction/extract_lfi.py
python extraction/fetch_world_bank.py   # GDP, population, CPI, exchange rate
```
Outputs in `data/processed/`:
- `lfi_depenses_institutions.csv`: one row per year × institution × spending nature (thousands of Ariary)
- `lfi_controles.csv`: every consistency check (row arithmetic, section totals, grand total)

## Load to BigQuery and build the models
```powershell
gcloud auth application-default login
$env:GCP_PROJECT_ID = "<your-project-id>"
python extraction/load_bigquery.py          # -> dataset mg_budget_raw
copy dbt\profiles.example.yml $HOME\.dbt\profiles.yml
cd dbt
dbt build                                   # seed + models + 24 tests
```

dbt layers:
| Layer | Model | Purpose |
|---|---|---|
| seed | `institution_mapping` | Maps each name printed in the law to a stable `institution_id` and a sector, so ministries can be followed across reshuffles |
| staging | `stg_lfi__depenses` | Typed, cleaned lines in Ariary |
| intermediate | `int_depenses_institutions` | Lines joined to the mapping |
| marts | `fct_budget`, `dim_institution` | Star schema |
| marts | `mart_budget_institution_annee` | Dashboard table (Looker Studio), accounting entries excluded |

Key test: `assert_total_egal_total_general_loi`. For every year, the modelled total must equal the TOTAL GENERAL printed in the law.

## Data sources
See [docs/sources.md](docs/sources.md).

## Author
Ny Tsiry David Razafindrazaka, Data Analyst based in Antananarivo, Madagascar.

## License

The code is released under the [MIT License](LICENSE). The source documents in `data/raw/` are official publications (and World Bank data) and remain under their publishers' terms.
