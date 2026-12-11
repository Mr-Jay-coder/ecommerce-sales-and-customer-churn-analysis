# Ecommerce Churn Analysis

This project generates sample ecommerce data, cleans it, and runs SQL analyses for revenue trends, customer churn, delivery delays, returns, and category performance.

## Run locally

Use Python 3.11 or later:

```bash
python -m pip install -r requirements.txt
python 01_generate_data.py
python 02_data_cleaning.py
python 03_sql_analysis.py
```

The generated CSV files and SQLite database are saved in `DATA/`. The SQL queries are written to `ecommerce_business_queries.sql`.

## Run on GitHub

The **Run ecommerce analysis** GitHub Actions workflow runs automatically on each push. To run it on demand, open the repository's **Actions** tab, select the workflow, and choose **Run workflow**.

After a successful run, download `ecommerce-analysis-output` from the workflow run's **Artifacts** section. Artifacts are retained for 14 days.
