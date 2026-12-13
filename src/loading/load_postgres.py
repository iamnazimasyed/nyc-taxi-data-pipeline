from getpass import getpass
import duckdb

CLEAN = "data/processed/yellow_2025-01_clean.parquet"
MONTH = "2025-01"

password = getpass("PostgreSQL password: ")
safe = password.replace("\\", "\\\\").replace("'", "\\'")
conn = f"host=localhost port=5432 dbname=nyc_taxi user=postgres password='{safe}'"

con = duckdb.connect()
con.execute("INSTALL postgres")
con.execute("LOAD postgres")
quoted = conn.replace("'", "''")
try:
    con.execute(f"ATTACH '{quoted}' AS pg (TYPE postgres)")
except duckdb.Error:
    raise SystemExit("Could not connect. Check the password, port and database name.")

# lowercase column names are easier to query in PostgreSQL
names = [r[0] for r in con.execute(f"DESCRIBE SELECT * FROM '{CLEAN}'").fetchall()]
columns = ", ".join(f'"{n}" AS {n.lower()}' for n in names)
query = f"SELECT {columns}, '{MONTH}' AS source_month FROM '{CLEAN}'"

con.execute(f"CREATE TABLE IF NOT EXISTS pg.public.yellow_trips AS {query} LIMIT 0")

# replace this month, so running twice does not create duplicates
con.execute("BEGIN")
con.execute(f"DELETE FROM pg.public.yellow_trips WHERE source_month = '{MONTH}'")
con.execute(f"INSERT INTO pg.public.yellow_trips {query}")
con.execute("COMMIT")

rows = con.execute("SELECT count(*) FROM pg.public.yellow_trips").fetchone()[0]
print(f"Rows in PostgreSQL: {rows:,}")