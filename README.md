# NYC Taxi Data Pipeline

A local data pipeline and star-schema warehouse for NYC Yellow Taxi trips (January 2025).

## Flow
Raw Parquet → quality checks and cleaning (DuckDB) → PostgreSQL → star schema

## Results
- 3,475,226 raw rows, 3,473,153 clean, 2,073 rejected
- Warehouse: `fact_trips` with date, payment type and location dimensions
- Busiest pickup zone: Midtown Center (169,859 trips)
- Busiest day by average trips: Thursday

## How to run
1. Download the January 2025 Yellow Taxi Parquet file and zone lookup CSV from NYC TLC into `data/raw/`
2. Create a PostgreSQL database named `nyc_taxi`
3. `pip install duckdb`
4. `python src/validation/clean.py`
5. `python src/loading/load_postgres.py`
6. `python src/loading/load_zones.py`
7. Run `sql/star_schema.sql` in pgAdmin

## Limitations and next steps
- One month of data, running locally
- Planned: Airflow orchestration, AWS (S3, Glue, Athena), Power BI dashboard