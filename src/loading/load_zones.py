from getpass import getpass
import duckdb

FILE = "data/raw/taxi_zone_lookup.csv"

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

query = f"""SELECT LocationID AS location_id, Borough AS borough,
    Zone AS zone, service_zone FROM read_csv('{FILE}')"""

con.execute(f"CREATE TABLE IF NOT EXISTS pg.public.dim_location AS {query} LIMIT 0")
con.execute("DELETE FROM pg.public.dim_location")
con.execute(f"INSERT INTO pg.public.dim_location {query}")

rows = con.execute("SELECT count(*) FROM pg.public.dim_location").fetchone()[0]
print(f"Zones loaded: {rows}")