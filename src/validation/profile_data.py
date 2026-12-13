"""Data quality profile for one month of NYC Yellow Taxi data.

Usage: python profile_data.py data/raw/yellow_tripdata_2025-01.parquet
"""
import re
import sys
from datetime import date
from pathlib import Path

import duckdb


def main(path_str):
    path = Path(path_str)
    if not path.is_file():
        sys.exit(f"File not found: {path}")
    match = re.search(r"(\d{4})-(\d{2})", path.name)
    if not match:
        sys.exit("File name must contain the month, e.g. 2025-01")
    year, month = int(match[1]), int(match[2])
    start = date(year, month, 1)
    end = date(year + month // 12, month % 12 + 1, 1)

    con = duckdb.connect()
    con.read_parquet(str(path)).create_view("trips")

    def count(where="TRUE"):
        return con.execute(f"SELECT count(*) FROM trips WHERE {where}").fetchone()[0]

    total = count()
    print(f"Rows: {total:,}")
    if total == 0:
        return

    print("\nNulls per column (only columns that have any):")
    for col in [r[0] for r in con.execute("DESCRIBE trips").fetchall()]:
        n = count(f'"{col}" IS NULL')
        if n:
            print(f"  {col:<24}{n:>12,}  ({n / total:.2%})")

    checks = {
        "pickup outside file month": f"tpep_pickup_datetime < DATE '{start}' OR tpep_pickup_datetime >= DATE '{end}'",
        "dropoff not after pickup": "tpep_dropoff_datetime <= tpep_pickup_datetime",
        "passenger_count = 0": "passenger_count = 0",
        "trip_distance <= 0": "trip_distance <= 0",
        "trip_distance > 100 miles": "trip_distance > 100",
        "negative fare_amount": "fare_amount < 0",
        "negative total_amount": "total_amount < 0",
    }
    print("\nSuspicious rows:")
    for name, where in checks.items():
        n = count(where)
        print(f"  {name:<28}{n:>12,}  ({n / total:.2%})")

    dups = total - con.execute("SELECT count(*) FROM (SELECT DISTINCT * FROM trips)").fetchone()[0]
    print(f"\nExact duplicate rows: {dups:,}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
