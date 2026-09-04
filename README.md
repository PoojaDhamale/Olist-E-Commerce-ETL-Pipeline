# 🛒 Olist ETL & Analytics Pipeline

A batch ETL pipeline that transforms Olist's Brazilian e-commerce dataset into a clean, validated PostgreSQL warehouse and provides SQL queries for business analysis.

## 📌 Overview

The [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) contains ~100K orders across 9 CSV files with real-world data quality issues such as missing values, invalid data, duplicate records, and inconsistent formats.

This project builds a repeatable ETL workflow to extract, clean, validate, and load the data into PostgreSQL.

## 🏗️ Architecture

```mermaid
flowchart LR
    A[Raw CSVs] -->|10K rows/batch| B[Extractor]
    B --> C[Transformer]
    C --> D[Validator]
    D --> E[Loader]
    E -->|ON CONFLICT DO NOTHING| F[(PostgreSQL)]
    F --> G[Business Analysis SQL]
```

## ✨ Key Features

- **Chunked Processing** — processes CSVs in 10,000-row batches for memory efficiency.
- **Data Transformation** — cleans, standardizes, and type-checks each dataset.
- **Data Validation** — detects missing, invalid, duplicate, and out-of-range values.
- **Idempotent Loading** — uses PostgreSQL constraints and `ON CONFLICT DO NOTHING`.
- **Flag, Don't Delete** — data quality issues are flagged instead of silently removing records.
- **Business Analysis** — includes 25 SQL queries covering sales, payments, logistics, customers, and reviews.
- **Automated Testing** — pytest tests for transformation and validation logic.

## 🛠️ Tech Stack

**Python · pandas · PostgreSQL · SQLAlchemy · psycopg2 · SQL · pytest**

## 📂 Project Structure

```text
ecommerce-etl-project/
│
├── data/
│   └── raw/                         # Olist CSV files
│
├── sql/
│   ├── schema.sql
│   └── business_analysis.sql
│
├── src/
│   ├── data_profiler.py
│   ├── extractor.py
│   ├── transformer.py
│   ├── validator.py
│   ├── loader.py
│   ├── pipeline.py
│   ├── database.py
│   └── validation_reports.py
│
├── tests/
│   ├── conftest.py
│   ├── test_transformer.py
│   └── test_validator.py
│
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
```

## 🚀 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure PostgreSQL

Create a PostgreSQL database and run:

```text
sql/schema.sql
```

Create a `.env` file in the project root:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=olist_bi
DB_USER=postgres
DB_PASSWORD=your_password
```

> **Important:** Never commit `.env` to GitHub.

### 3. Add Dataset

Download the [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place the 9 CSV files inside:

```text
data/raw/
```

## ▶️ Run

Run the ETL pipeline:

```bash
python src/pipeline.py
```

Generate the post-load data quality report:

```bash
python src/validation_reports.py
```

## 🧪 Testing

Run:

```bash
pytest tests/ -v
```

**15 tests passed**

Tests cover:

- Data transformation
- Text standardization
- Order lifecycle anomaly detection
- Payment flag logic
- Invalid numeric values
- Missing and invalid values
- Duplicate detection
- Validation edge cases

## 📊 Business Analysis

`sql/business_analysis.sql` contains **25 SQL queries** covering:

- Sales and order trends
- Product and category performance
- Payment methods and installments
- Delivery performance
- Customer behavior
- Review analysis
- Cancellation rates
- Sales by state and city

## 👩‍💻 Author

**Pooja Dhamale**

B.E. — Artificial Intelligence & Data Science

[GitHub](https://github.com/PoojaDhamale)

---

## ⭐ If You Find This Project Useful

If you found this project interesting, consider giving the repository a ⭐ on GitHub.
