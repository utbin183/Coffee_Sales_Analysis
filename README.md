# Coffee Shop Sales Analysis

An end-to-end data analytics project examining sales performance across three Maven Roasters coffee shops in New York City. The project uses Python for data cleaning, PostgreSQL for data storage and analysis, and Power BI for interactive reporting. The goal is to identify sales trends, understand product and store performance, and support operational decisions.

## Business objectives

- Track monthly revenue and month-over-month growth.
- Identify best- and lowest-selling products by quantity.
- Compare revenue and average recorded transaction value across stores.
- Identify peak transaction hours and evaluate afternoon sales.
- Break down revenue changes into transaction volume and average transaction value effects.
- Translate findings into business recommendations and measurable follow-up actions.

## Dataset

**Source:** [Maven Analytics – Coffee Shop Sales](https://mavenanalytics.io/data-playground/coffee-shop-sales)

The dataset contains simulated sales records for a fictional coffee chain, covering January 1 to June 30, 2023.

| Attribute | Value |
| --- | --- |
| Records | 149,116 |
| Source columns | 11 |
| Calendar days | 181 |
| Store locations | 3 (Astoria, Hell's Kitchen, Lower Manhattan) |
| Product SKUs | 80 |
| Product categories | 9 |
| Product types | 29 |

Each row represents a recorded transaction ID associated with one product, its quantity, price, store, date and time. Transaction IDs do not identify unique customers or complete multi-item receipts. Monetary values are reported in source units because the workbook does not explicitly specify a currency.

## Technology stack

| Tool | Purpose |
| --- | --- |
| Python, Pandas, NumPy, openpyxl | Data profiling, cleaning, validation and independent analysis |
| PostgreSQL, psycopg | Relational data storage and database access |
| SQL | Aggregation, ranking, window functions and revenue decomposition |
| Power BI, DAX | Data modeling, interactive KPIs, reporting and conditional formatting |
| Jupyter, Matplotlib | Exploratory analysis notebook |

## Data pipeline

```mermaid
flowchart LR
    A[Source Excel] --> B[Python cleaning and validation]
    B --> C[Cleaned CSV]
    C --> D[PostgreSQL]
    C --> E[Pandas reference analysis]
    D --> F[SQL analysis]
    E --> G[Reconciliation]
    F --> G
    D --> H[Power BI]
    G --> I[Business insights]
    H --> I
```

1. **Data cleaning:** Validate schema, data types, missing values, duplicate IDs, numeric ranges and product/store mappings. Trim trailing whitespace in 1,952 product descriptions without adding or deleting records.
2. **Data storage:** Load the cleaned CSV into PostgreSQL using a staging table, primary and foreign keys, constraints and transaction-based validation. Retain historical unit prices in the transaction table.
3. **Data analysis:** Produce ten analytical outputs using SQL and independently calculate the same results using Pandas. Compare grouped counts, monetary totals and derived metrics.
4. **Data visualization:** Build a Power BI star schema and three interactive report pages. Use a Calendar dimension, DAX measures, slicers and conditional formatting.
5. **Business insights:** Interpret the results and propose actions, success metrics and additional data requirements.

## Data model

The PostgreSQL schema `coffee_sales` contains three tables and a consolidated view, `v_sales`. In Power BI, a Calendar dimension is added to the transaction, store and product tables.

```mermaid
erDiagram
    CALENDAR ||--o{ TRANSACTIONS : date
    STORES ||--o{ TRANSACTIONS : store_id
    PRODUCTS ||--o{ TRANSACTIONS : product_id
    CALENDAR {
        date Date PK
    }
    STORES {
        int store_id PK
        string store_location
    }
    PRODUCTS {
        int product_id PK
        string product_category
        string product_type
        string product_detail
    }
    TRANSACTIONS {
        int transaction_id PK
        date transaction_date FK
        time transaction_time
        int transaction_qty
        int store_id FK
        int product_id FK
        decimal unit_price
    }
```

The diagram represents the Power BI model. Relationships are one-to-many, with single-direction filtering from dimensions to the fact table. `Calendar` is a Power BI dimension, not an additional table in the PostgreSQL schema.

## Key performance indicators

| KPI | Jan–Jun 2023 |
| --- | ---: |
| Total revenue | 698,812.33 |
| Total recorded transactions | 149,116 |
| Total quantity sold | 214,470 |
| Average transaction value | 4.69 |
| Weighted average selling price | 3.26 |
| Average daily revenue | 3,860.84 |
| Average daily transactions | 823.85 |

Revenue is calculated as the sum of quantity multiplied by unit price. Average transaction value is revenue divided by distinct transaction IDs; average selling price is revenue divided by total quantity. Daily KPIs use the 181 calendar days in the full analysis period.


## Key findings and recommendations

| Finding | Business recommendation |
| --- | --- |
| June revenue reached 166,485.88, up **103.83%** from January. February total revenue fell 6.77%, but revenue per day rose 3.21%. | Track both monthly totals and daily averages when assessing growth and planning capacity. |
| Approximately **87.75%** of the May-to-June revenue increase is attributable to transaction volume in the arithmetic decomposition. | Monitor transaction volume and average recorded transaction value separately; investigate the drivers of demand. |
| The highest- and lowest-revenue stores differ by only **2.81%**, relative to the lowest store. Lower Manhattan has fewer recorded transactions but the highest average value per ID. | Investigate store-level sales mix and transaction volume rather than treating the lowest-revenue location as the least profitable. |
| Coffee and Tea contribute **66.74%** of total revenue. | Prioritize availability of core categories and monitor stockouts, waste and margins when these data become available. |
| The five highest-volume SKUs account for **10.81%** of total quantity, with only 144 units separating first and fifth place. | Review demand across the leading products; assess low-volume SKUs using availability, prices and margins before removing them. |
| Both available data versions indicate a peak at **10:00–10:59**, with around 36% of transactions recorded from 08:00 to 10:59. Hourly counts remain provisional. | Reconcile hourly counts, then measure waiting times and workload before testing staffing or preparation changes. |

These findings describe the observed period, not causal effects. Recommendations are proposed actions, not implemented changes or measured business improvements.



## Repository structure

```text
Coffee_Sales_Analysis/
├── data/
│   ├── raws/                   
│   ├── processed/               
│   └── analysis/                
├── scripts/
│   ├── data_cleaning.py
│   ├── data_storage.py
│   └── data_analysis.py
├── sql/
│   ├── schema.sql
│   └── analysis.sql
├── notebooks/
│   └── eda.ipynb
├── dashboard/
│   └── Coffee_Analysis.pbix
├── docs/
│   ├── 01_business_understanding.md
│   ├── 02_data_collection.md
│   ├── 03_data_cleaning.md
|   ├── 04_data_storage.md
|   ├── 05_data_analysis.md
│   └── 06_business_insights.md
├── requirements.txt
├── .gitignore
└── README.md
```



## Getting started

### Prerequisites

- Python (3.11 recommended; the exact project environment has not been version-pinned)
- PostgreSQL Server, running locally or on an accessible host
- Database credentials with permission to create the target database/schema or use an appropriately provisioned database
- Power BI Desktop on Windows for the interactive report

Run the following commands from the project root in Windows PowerShell.

### 1. Install Python dependencies

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Prepare and clean the data

Download the workbook from Maven Analytics, then place it at `data/raws/Coffee Shop Sales.xlsx`.

```powershell
python scripts/data_cleaning.py --input "data/raws/Coffee Shop Sales.xlsx" --output "data/processed/cleaned_sales.csv"
```

If the source is stored in `data/raw/` instead, update the input path accordingly. The script creates `cleaned_sales.csv` and `cleaning_report.json`.

### 3. Load PostgreSQL

Start PostgreSQL and use its actual port (5432 is the default).

```powershell
python scripts/data_storage.py --validate-only
python scripts/data_storage.py --port 5432
```

The script uses `coffee_sales_db` and the `coffee_sales` schema by default. A password prompt is provided; do not hard-code or commit database credentials. A successful import generates `storage_report.json`. The validation-only command checks the source, not the database.

### 4. Run the analysis

```powershell
# Independent Pandas reference (optional)
python scripts/data_analysis.py --csv-only

# SQL analysis and SQL/Pandas reconciliation
python scripts/data_analysis.py --port 5432
```

Use the same connection parameters as in the storage step. Database-mode outputs are saved under `data/analysis/postgresql/` after comparison succeeds. The CSV-only mode writes under `data/analysis/csv_reference/` and does not certify database results.

To explore the optional notebook:

```powershell
jupyter notebook notebooks/eda.ipynb
```

### 5. Open the report

Open `dashboard/Coffee_Analysis.pbix` in Power BI Desktop. Update the PostgreSQL connection to the database used above, enter credentials locally, refresh the report and verify the date filters and KPIs. The screenshots provide a static preview without requiring a database connection.

## Validation status

| Check | Status |
| --- | --- |
| Schema, null checks, transaction ID uniqueness and CSV round-trip | Passed in recorded cleaning run |
| PostgreSQL import and full-row comparison | Passed in recorded local run |
| Ten SQL/Pandas analytical outputs | Passed in recorded local run |
| Overall KPIs and monthly totals in Power BI | Matched the reported analysis totals |
| Hour and store-hour reconciliation across available dataset versions | Open |
| Full Power BI slicer and interaction testing | Pending final verification |

The reference CSV contains 18,545 transactions at 10:00, while the local Power BI screenshot shows 18,550. The total number of transactions is identical, but the hourly distributions differ. Hour-level results must be reconciled using the same source snapshot before they are treated as final. The recorded local validation results do not establish that all available files are identical.



## Limitations

- The dataset covers six months of simulated historical transactions, not current business activity or a full year.
- No customer or receipt identifiers are available to calculate retention, unique customers or basket-level metrics.
- No cost, inventory, staffing, opening-hour or promotion data are available to establish profitability, stockouts, optimal staffing or causal marketing effects.
- Dependency versions and report portability should be verified in a clean environment before claiming full reproducibility.




