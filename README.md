# Olist ETL & Analytics Pipeline

A batch ETL pipeline that turns Olist's raw Brazilian e-commerce export into a
clean, validated PostgreSQL warehouse — plus a set of SQL queries for business
analysis on top of it.

## Problem Statement

The [Olist dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
is a real-world marketplace export: ~100k orders spread across 9 separate CSV
files, with the kinds of data quality issues you'd actually expect from a
production system — missing delivery dates on "delivered" orders, invalid
installment counts, duplicate review IDs, inconsistent text casing, and no
guaranteed referential integrity between files.

Raw CSVs like this aren't directly useful for analysis. Before anyone can
answer a basic business question — "what's our average delivery time," "which
categories sell best," "are we losing money on freight" — the data needs to be
cleaned, checked for quality issues, and loaded into a structure that supports
real queries. Doing that by hand, or re-running ad hoc scripts each time, isn't
repeatable and doesn't scale past a one-off analysis.

## Solution

This project builds a repeatable ETL pipeline that:

- reads each CSV in memory-safe chunks instead of loading everything at once
- standardizes and type-checks every field per dataset
- flags data quality issues instead of silently dropping rows
- loads into PostgreSQL with duplicate-safe upserts, so re-running the pipeline
  is always safe
- exposes the cleaned data through 25 business-analysis SQL queries and a
  post-load data quality report

## Architecture

```mermaid
flowchart LR
    A[Raw CSVs<br/>data/raw/] -->|extract_in_chunks<br/>10k rows/batch| B[Extractor]
    B --> C[Transformer]
    C -->|clean + standardize<br/>+ flag anomalies| D[Validator]
    D -->|per-chunk checks| E[Loader]
    E -->|upsert, ON CONFLICT<br/>DO NOTHING| F[(PostgreSQL)]
    F --> G[Business Analysis<br/>SQL queries]

    style F fill:#336791,color:#fff
```

Each of the 9 raw CSVs streams through the pipeline in 10,000-row chunks rather
than being loaded fully into memory. Every chunk is transformed, validated, and
inserted before the next one starts.

## Key Features

- **Chunked processing** — handles datasets larger than available memory
- **Per-dataset validation** — missing keys, out-of-range values, invalid
  enums, and in-chunk duplicate detection, with a pass/fail + issue list per batch
- **Idempotent loads** — safe to re-run; `ON CONFLICT DO NOTHING` plus database-
  level primary keys/unique indexes catch duplicates across the whole dataset,
  not just within one chunk
- **Data quality flags, not deletions** — anomalies are surfaced, not silently
  discarded (see below)
- **Tested core logic** — pytest coverage on the transformation and validation
  functions most likely to break silently

## Tech Stack

Python, pandas, SQLAlchemy, psycopg2, PostgreSQL, pytest

## Project Structure

```
ecommerce-etl-project/
├── data/raw/                  # source CSVs (not included, see Setup)
├── sql/
│   ├── schema.sql              # table DDL + data quality check queries
│   └── business_analysis.sql   # 25 business/BI queries
├── src/
│   ├── data_profiler.py        # standalone CSV profiling (row counts, dtypes, missing values)
│   ├── extractor.py            # chunked CSV reading
│   ├── transformer.py          # cleaning + standardization per dataset
│   ├── validator.py            # per-dataset data quality checks
│   ├── loader.py               # batch inserts into PostgreSQL
│   ├── pipeline.py             # orchestrates the full ETL run
│   ├── database.py             # connection smoke test
│   └── validation_reports.py   # post-load data quality report
├── tests/
    ├── conftest.py
│   ├── test_transformer.py
│   └── test_validator.py
├── .env                        # DB credentials (not committed)
└── .gitignore
```

## Setup

1. Install dependencies:
   ```
  pip install -r requirements.txt
   ```
2. Create a PostgreSQL database and run `sql/schema.sql` against it.
3. Create a `.env` file in the project root:
   ```
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=olist_bi
   DB_USER=postgres
   DB_PASSWORD=your_password
   ```
4. Download the [Olist dataset from Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)
   and place the 9 CSVs in `data/raw/`.

## Running It

```
python src/pipeline.py
```

Processes all 9 datasets — transforming, validating, and loading each in
10,000-row chunks — and prints a summary per file (rows processed, validation
warnings, rows inserted vs. duplicates skipped).

Once loaded, `python src/validation_reports.py` runs post-load data quality
checks (missing values, lifecycle date ordering, etc.) directly against the
database.

## Testing

Core transformation and validation logic is covered by pytest:

```
pytest tests/ -v
```

```
15 passed in 0.68s
```

Tests cover text standardization, order-lifecycle anomaly flags (both
triggered and not-triggered cases), payment flag logic, the misspelled-column
fix, numeric coercion of bad data, and the validator's handling of missing/
invalid values, unknown enums, empty chunks, and unknown dataset names.

## Design Decision: Flag, Don't Delete

Data-quality anomalies — missing delivery dates, invalid installment counts,
duplicate review IDs — are **flagged during transformation, not deleted**.
Boolean flag columns surface these issues, but they're stripped before the
data reaches the database (`VALIDATION_ONLY_COLUMNS` in `pipeline.py`), so
they never pollute the production schema. The reasoning: silently discarding
real business data because it looks "wrong" is riskier than surfacing it and
letting a human decide what to do with it.

## Business Insights

A sample of what `sql/business_analysis.sql` answers once the data is loaded:

- Monthly sales and order volume trends
- Top-selling product categories and top individual products
- Payment method and installment usage breakdown
- Delivery performance: on-time vs. late, average delivery days by month
- Review scores by category (best/worst rated, with a minimum review count
  to avoid noise from small samples)
- Repeat vs. one-time customer split, and orders-per-customer distribution
- Cancellation rate and sales by customer state/city

25 queries total, covering sales, logistics, payments, and customer behavior.


## Author

**Pooja Dhamale**

B.E. — Artificial Intelligence & Data Science

[GitHub](https://github.com/PoojaDhamale)

---

##  If You Find This Project Useful

If you found this project interesting, consider giving the repository a on GitHub.