import os
import re
import sys
import urllib.request

if len(sys.argv) != 2 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", sys.argv[1]):
    sys.exit("Usage: python src/ingestion/download.py YYYY-MM")

name = f"yellow_tripdata_{sys.argv[1]}.parquet"
url = f"https://d37ci6vzurychx.cloudfront.net/trip-data/{name}"
target = f"data/raw/{name}"

if os.path.exists(target):
    sys.exit(f"Already downloaded: {target}")

os.makedirs("data/raw", exist_ok=True)
urllib.request.urlretrieve(url, target + ".part")
os.replace(target + ".part", target)
print(f"Saved {target} ({os.path.getsize(target) / 1e6:.1f} MB)")