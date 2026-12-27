import re
import sys
from datetime import date

from pyspark.sql import SparkSession, functions as F

if len(sys.argv) != 4 or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", sys.argv[1]):
    sys.exit("Usage: clean_spark.py YYYY-MM INPUT_PARQUET OUTPUT_DIR")

month, in_path, out_path = sys.argv[1:]
year, mm = int(month[:4]), int(month[5:])
start = date(year, mm, 1).isoformat()
end = date(year + mm // 12, mm % 12 + 1, 1).isoformat()

spark = SparkSession.builder.appName(f"clean-taxi-{month}").getOrCreate()
raw = spark.read.parquet(in_path)

pickup = F.col("tpep_pickup_datetime")
dropoff = F.col("tpep_dropoff_datetime")

checked = (
    raw
    .withColumn(
        "reject_reason",
        F.when((pickup < F.lit(start)) | (pickup >= F.lit(end)), "outside_month")
         .when(dropoff <= pickup, "invalid_times"),
    )
    .withColumn("is_negative_fare", F.col("fare_amount") < 0)
    .withColumn("is_zero_distance", F.col("trip_distance") <= 0)
    .withColumn("is_long_distance", F.col("trip_distance") > 100)
    .withColumn("is_zero_passenger", F.coalesce(F.col("passenger_count") == 0, F.lit(False)))
)

clean = (checked.filter(F.col("reject_reason").isNull()).drop("reject_reason")
         .withColumn("pickup_date", F.to_date("tpep_pickup_datetime")))
rejected = checked.filter(F.col("reject_reason").isNotNull())

# overwrite replaces this month's output only, so reruns do not duplicate
(clean.repartition("pickup_date").write.mode("overwrite")
      .partitionBy("pickup_date").parquet(f"{out_path}/clean"))
rejected.coalesce(1).write.mode("overwrite").parquet(f"{out_path}/rejected")

print("Raw:", f"{raw.count():,}")
print("Clean:", f"{spark.read.parquet(f'{out_path}/clean').count():,}")
print("Rejected:", f"{spark.read.parquet(f'{out_path}/rejected').count():,}")
spark.stop()