# NYC Taxi Data Pipeline

A local data pipeline and star-schema warehouse for NYC Yellow Taxi trips (January 2025).

## Flow
Raw Parquet → quality checks and cleaning (DuckDB) → PostgreSQL → star schema

## Results
- 3,475,226 raw rows, 3,473,153 clean, 2,073 rejected
- Warehouse: `fact_trips` with date, payment type and location dimensions
- Busiest pickup zone: Midtown Center (169,859 trips)
- Busiest day by average trips: Thursday
- Two months loaded (Jan and Feb 2025): 7,045,501 trips in fact_trips
- Backfill tested: reloading January leaves February unchanged

## How to run
1. `pip install duckdb`
2. Create a PostgreSQL database named `nyc_taxi` and run `sql/star_schema.sql` once
3. Download the zone lookup CSV from NYC TLC into `data/raw/`
4. For each month (example: 2025-02):
   ```
   python src/ingestion/download.py 2025-02
   python src/validation/clean.py 2025-02
   python src/loading/load_postgres.py 2025-02
   python src/loading/load_fact.py 2025-02
   ```
5. Run `python src/loading/load_zones.py` once

Re-running a month replaces only that month's rows.

## Limitations and next steps
- One month of data, running locally
- Planned: Airflow orchestration, AWS (S3, Glue, Athena), Power BI dashboard