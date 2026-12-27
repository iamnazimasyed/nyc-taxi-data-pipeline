import re
import sys
from datetime import date
from getpass import getpass

import duckdb

if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", sys.argv[1]):
    sys.exit("Usage: python src/loading/load_fact.py YYYY-MM")

MONTH = sys.argv[1]
year, mm = int(MONTH[:4]), int(MONTH[5:])
start = date(year, mm, 1)
end = date(year + mm // 12, mm % 12 + 1, 1)

password = getpass("PostgreSQL password: ")
safe = password.replace("\\", "\\\\").replace("'", "\\'")
conn = f"host=localhost port=5432 dbname=nyc_taxi user=postgres password='{safe}'"
quoted = conn.replace("'", "''")

con = duckdb.connect()
con.execute("INSTALL postgres")
con.execute("LOAD postgres")
try:
    con.execute(f"ATTACH '{quoted}' AS pg (TYPE postgres)")
except duckdb.Error:
    raise SystemExit("Could not connect. Check the password.")

sql = f"""
DO $$
BEGIN
    DELETE FROM fact_trips
    WHERE pickup_date >= DATE '{start}' AND pickup_date < DATE '{end}';
    INSERT INTO fact_trips (pickup_date, payment_type_id, pickup_location_id,
        dropoff_location_id, trip_distance, fare_amount, tip_amount, total_amount)
    SELECT tpep_pickup_datetime::date, payment_type, pulocationid,
        dolocationid, trip_distance, fare_amount, tip_amount, total_amount
    FROM yellow_trips WHERE source_month = '{MONTH}';
END $$
"""
con.execute("CALL postgres_execute('pg', ?)", [sql])

total = con.execute("SELECT count(*) FROM pg.public.fact_trips").fetchone()[0]
print(f"fact_trips now has {total:,} rows")