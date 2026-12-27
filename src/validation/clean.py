import os
import re
import sys
from datetime import date

import duckdb

if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", sys.argv[1]):
    sys.exit("Usage: python src/validation/clean.py YYYY-MM")

month = sys.argv[1]
year, mm = int(month[:4]), int(month[5:])
start = date(year, mm, 1)
end = date(year + mm // 12, mm % 12 + 1, 1)

RAW = f"data/raw/yellow_tripdata_{month}.parquet"
CLEAN = f"data/processed/yellow_{month}_clean.parquet"
REJECTED = f"data/rejected/yellow_{month}_rejected.parquet"

if not os.path.exists(RAW):
    sys.exit(f"Missing file: {RAW}")
os.makedirs("data/processed", exist_ok=True)
os.makedirs("data/rejected", exist_ok=True)

con = duckdb.connect()
con.execute(f"""
    CREATE VIEW checked AS
    SELECT *,
        CASE
            WHEN tpep_pickup_datetime < DATE '{start}'
              OR tpep_pickup_datetime >= DATE '{end}' THEN 'outside_month'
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

for name, source in [("Raw", RAW), ("Clean", CLEAN), ("Rejected", REJECTED)]:
    rows = con.execute(f"SELECT count(*) FROM '{source}'").fetchone()[0]
    print(f"{name}: {rows:,}")