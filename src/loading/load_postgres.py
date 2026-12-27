import re
import sys
from getpass import getpass

import duckdb

if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", sys.argv[1]):
    sys.exit("Usage: python src/loading/load_postgres.py YYYY-MM")

MONTH = sys.argv[1]
CLEAN = f"data/processed/yellow_{MONTH}_clean.parquet"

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

names = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{CLEAN}'").fetchall()]
columns = ", ".join(f'"{n}" AS {n.lower()}' for n in names)
query = f"SELECT {columns}, '{MONTH}' AS source_month FROM '{CLEAN}'"

con.execute(f"CREATE TABLE IF NOT EXISTS pg.public.yellow_trips AS {query} LIMIT 0")

# replace only this month, so reruns and backfills do not create duplicates
con.execute("BEGIN")
con.execute(f"DELETE FROM pg.public.yellow_trips WHERE source_month = '{MONTH}'")
con.execute(f"INSERT INTO pg.public.yellow_trips {query}")
con.execute("COMMIT")

total = con.execute("SELECT count(*) FROM pg.public.yellow_trips").fetchone()[0]
month_rows = con.execute(
    f"SELECT count(*) FROM pg.public.yellow_trips WHERE source_month = '{MONTH}'"
).fetchone()[0]
print(f"{MONTH}: {month_rows:,} rows | whole table: {total:,}")