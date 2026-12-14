# Dashboard

## Web page (no account needed)
`index.html` is a self-contained page in French for the general public. Download it and open it in any browser.

After updating the CSVs, rebuild it (edit `template.html`, never `index.html`):

```powershell
python dashboard/build.py
```

## Looker Studio

**Looker Studio report:** https://lookerstudio.google.com/reporting/680ac8cd-6616-40fa-8bc6-b3447476a408

Status: work in progress. Page 1 (overview) is done; the other pages are planned in [../docs/looker-studio.md](../docs/looker-studio.md). The report is private until it is finished.

Data sources (BigQuery project `madagascar-budget-2062`):
- `mg_budget_marts.mart_budget_institution_annee`
- `mg_budget_marts.mart_budget_detail`
