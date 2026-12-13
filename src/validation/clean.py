import os
import duckdb

RAW = "data/raw/yellow_tripdata_2025-01.parquet"
CLEAN = "data/processed/yellow_2025-01_clean.parquet"
REJECTED = "data/rejected/yellow_2025-01_rejected.parquet"

os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/rejected", exist_ok=True)

con = duckdb.connect()
con.execute(f"""
    CREATE VIEW checked AS
    SELECT *,
        CASE
            WHEN tpep_pickup_datetime < DATE '2025-01-01'
              OR tpep_pickup_datetime >= DATE '2025-02-01' THEN 'outside_month'
            WHEN tpep_dropoff_datetime <= tpep_pickup_datetime THEN 'invalid_times'
        END AS reject_reason,
        fare_amount < 0 AS is_negative_fare,
        trip_distance <= 0 AS is_zero_distance,
        trip_distance > 100 AS is_long_distance,
        coalesce(passenger_count = 0, FALSE) AS is_zero_passenger
    FROM '{RAW}'
""")

con.execute(f"""COPY (SELECT * EXCLUDE (reject_reason) FROM checked
    WHERE reject_reason IS NULL) TO '{CLEAN}' (FORMAT parquet)""")
con.execute(f"""COPY (SELECT * FROM checked
    WHERE reject_reason IS NOT NULL) TO '{REJECTED}' (FORMAT parquet)""")

for name, source in [("Raw", f"'{RAW}'"), ("Clean", f"'{CLEAN}'"), ("Rejected", f"'{REJECTED}'")]:
    rows = con.execute(f"SELECT count(*) FROM {source}").fetchone()[0]
    print(f"{name}: {rows:,}")