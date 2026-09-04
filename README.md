 🛒 Olist ETL & Analytics Pipeline

A batch ETL pipeline that transforms Olist's Brazilian e-commerce dataset into a clean, validated PostgreSQL warehouse and provides SQL queries for business analysis.

## 📌 Overview

The Olist dataset contains ~100K orders across 9 CSV files with real-world data quality issues such as missing values, invalid data, duplicate records, and inconsistent formats.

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
✨ Key Features
Chunked Processing — processes CSVs in 10,000-row batches for memory efficiency.
Data Transformation — cleans, standardizes, and type-checks each dataset.
Data Validation — detects missing, invalid, duplicate, and out-of-range values.
Idempotent Loading — uses PostgreSQL constraints and ON CONFLICT DO NOTHING.
Flag, Don't Delete — data quality issues are flagged instead of silently removing records.
Business Analysis — includes 25 SQL queries covering sales, payments, logistics, customers, and reviews.
Automated Testing — pytest tests for transformation and validation logic.
🛠️ Tech Stack

Python · pandas · PostgreSQL · SQLAlchemy · psycopg2 · SQL · pytest

📂 Project Structure
ecommerce-etl-project/
│
├── data/
│   └── raw/                         # Olist CSV files
├── sql/
│   ├── schema.sql
│   └── business_analysis.sql
├── src/
│   ├── data_profiler.py
│   ├── extractor.py
│   ├── transformer.py
│   ├── validator.py
│   ├── loader.py
│   ├── pipeline.py
│   ├── database.py
│   └── validation_reports.py
├── tests/
│   ├── conftest.py
│   ├── test_transformer.py
│   └── test_validator.py
├── .env.example
├── .gitignore
├── README.md
└── requirements.txt
🚀 Setup
1. Install Dependencies
pip install -r requirements.txt
2. Configure PostgreSQL

Create a PostgreSQL database and run:

sql/schema.sql

Create a .env file:

DB_HOST=localhost
DB_PORT=5432
DB_NAME=olist_bi
DB_USER=postgres
DB_PASSWORD=your_password
3. Add Dataset

Download the Olist Brazilian E-Commerce Dataset and place the 9 CSV files inside:

data/raw/
▶️ Run
python src/pipeline.py

Generate the post-load data quality report:

python src/validation_reports.py
🧪 Testing
pytest tests/ -v

15 tests passed

📊 Business Analysis

sql/business_analysis.sql contains 25 SQL queries covering:

Sales and order trends
Product and category performance
Payment methods and installments
Delivery performance
Customer behavior
Review analysis
Cancellation rates
Sales by state and city
👩‍💻 Author

Pooja Dhamale
B.E. — Artificial Intelligence & Data Science

GitHub
