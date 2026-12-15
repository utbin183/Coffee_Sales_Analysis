# 05. Data Analysis – Coffee Shop Sales

## Scope and methodology

Period: 2023-01-01 through 2023-06-30, inclusive. PostgreSQL source: `coffee_sales.v_sales` (joins transactions, stores and products). Independent reference: `data/processed/cleaned_sales.csv`. The analysis is descriptive and diagnostic, not causal. A transaction means a recorded transaction ID, not a unique customer or confirmed multi-item receipt. Currency is not confirmed in the workbook.

## How to run

From project root, with the existing virtual environment activated:

```powershell
python -m pip install pandas numpy "psycopg[binary]"
python scripts/data_analysis.py --csv-only
python scripts/data_analysis.py --port 5432
```

Use the same port as the successful storage run. Password is requested without echo (or read from PGPASSWORD); never commit credentials. SQL is read-only, with a repeatable-read snapshot. Each named SELECT in `sql/analysis.sql` can also be run individually in pgAdmin. The optional notebook `notebooks/eda.ipynb` uses Pandas; install `jupyter` and `matplotlib` to run it. Run it from its directory or the project root.

## Query outputs

| Business question | Output | Method |
|---|---|---|
| Overall KPIs | kpi_summary.csv | Counts, sums, ratios |
| BQ01, BQ08 | monthly_sales.csv | Monthly aggregation, LAG, symmetric decomposition |
| BQ02, BQ05 | product_sales.csv | Group by SKU, quantity ranking |
| BQ03 | hourly_sales.csv | Hour extraction |
| BQ04 | store_sales.csv | Store grouping and revenue share |
| BQ06 | daypart_sales.csv | CASE WHEN |
| BQ07 | monthly_store_sales.csv | Month and store grouping, average transaction value |
| Supplement | category_sales.csv | Category contribution |
| Supplement | weekday_sales.csv | ISO weekday and revenue per observed date |
| Supplement | hourly_store_sales.csv | Store and hour grouping |

Results are written to `data/analysis/postgresql/` only after the SQL/Pandas comparison succeeds. `--csv-only` writes to `data/analysis/csv_reference/` and reports `CSV_REFERENCE_ONLY` (not a database PASS). `analysis_report.json` records status, hash and result row counts. If a storage report exists beside the CSV, its hash and status must match. The supplied reference CSV has a different byte-level SHA-256 from the user's Windows storage log; KPI totals match, but file identity is not asserted (serialization differences are possible). Use the local CSV and local storage report together.

## KPI definitions and reference results

| KPI | Value |
|---|---:|
| Total Revenue | 698812.33 |
| Total Transactions | 149116 |
| Total Quantity Sold | 214470 |
| Average Transaction Value | 4.686367 |
| Average Quantity per Transaction | 1.438276 |
| Average Selling Price | 3.258322 |
| Average Daily Revenue | 3860.841602 |
| Average Transactions per Calendar Day | 823.845304 |
| Observed selling days / calendar days | 181 / 181 |

Revenue is quantity times recorded unit price. Monthly growth = 100 × (current − previous) / previous; January is blank because December is not available. Share is calculated over the full analysis period. Average selling price is quantity-weighted. Ratios use NULL for zero denominators in SQL. No month is missing within this observed range.

## Findings (Pandas reference; database run pending)

| Month | Revenue | Transactions | MoM % |
|---|---:|---:|---:|
| January | 81677.74 | 17314 | — |
| February | 76145.19 | 16359 | -6.77 |
| March | 98834.68 | 21229 | 29.80 |
| April | 118941.08 | 25335 | 20.34 |
| May | 156727.76 | 33527 | 31.77 |
| June | 166485.88 | 35352 | 6.23 |

- June revenue is 103.83% above January; this is not an annual growth rate. February has fewer calendar days, so also compare daily revenue.
- Highest quantity SKU: Earl Grey Rg (4708); lowest observed SKU: Dark chocolate (118). Compare comparable categories and sizes before decisions.
- Peak recorded hour: 10:00–10:59 (18545 transactions). Hours 08:00–10:59 also warrant operational review. Counts do not measure footfall or staffing capacity.
- Hell's Kitchen: 236511.17; Astoria: 232243.91; Lower Manhattan: 230057.25. Lowest revenue does not imply lowest profitability.
- Daypart definitions: early 00–05, morning 06–11, afternoon 12–16, evening 17–23. Morning recorded 81751 transactions and revenue 388288.67; afternoon 44427 and 204720.83; evening 22938 and 105802.83. The windows differ in duration and observed hours, so compare per hour/store/day and confirm opening hours before concluding afternoon demand is weak.
- June average recorded transaction values: Astoria 4.5960; Lower Manhattan 4.8199; Hell's Kitchen 4.7185.
- Coffee and Tea contribute 66.74% of revenue.

## Diagnostic decomposition (BQ08)

Revenue = N × A, with N = recorded transactions and A = average recorded transaction value. For adjacent months, allocate the interaction symmetrically:

- Transaction effect = (N1 − N0) × (A1 + A0) / 2.
- Value effect = (A1 − A0) × (N1 + N0) / 2.
- Sum of both effects equals revenue change (allow for rounding only).

May to June revenue increased 9758.12. Transaction effect: 8562.95; value effect: 1195.17. This is an arithmetic attribution, not proof of the causes of customer behavior. January has no baseline and its effects are blank.

## Validation and limitations

The reference run validates that each grouped result reconciles to overall revenue, quantities and transaction IDs (unique in this dataset), and that both decomposition effects reconcile. The runner compares every output field between SQL and Pandas: exact counts, monetary totals at 1/100 precision, and tolerance 1e-6 for derived ratios/effects. PostgreSQL execution must be confirmed on the user's machine; no local PostgreSQL server was available in the authoring environment. The notebook is an optional learning companion. No profit, retention, actual receipt basket, causal promotion effect or precise staffing demand can be inferred from this dataset.

## Completion checklist

- [x] Write ten SQL queries and independent Pandas reference.
- [x] Run reference on the supplied CSV and reconcile aggregates.
- [ ] Run PostgreSQL comparison on the user's machine; verify `status: PASS`.
- [ ] Review query logic independently in pgAdmin and record learning notes.
- [ ] Proceed to Power BI only after validating data sources.
