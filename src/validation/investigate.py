import duckdb

FILE = "data/raw/yellow_tripdata_2025-01.parquet"

for title, condition in [
    ("Missing passenger_count", "passenger_count IS NULL"),
    ("Negative fare", "fare_amount < 0"),
]:
    print(title)
    duckdb.sql(f"""
        SELECT payment_type, count(*) AS trips
        FROM '{FILE}'
        WHERE {condition}
        GROUP BY payment_type
        ORDER BY trips DESC
    """).show()