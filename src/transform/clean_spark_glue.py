import sys
from datetime import date

from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession, functions as F

args = getResolvedOptions(sys.argv, ["month", "input_path", "output_root"])
month, in_path, root = args["month"], args["input_path"], args["output_root"].rstrip("/")

year, mm = int(month[:4]), int(month[5:])
start = date(year, mm, 1).isoformat()
end = date(year + mm // 12, mm % 12 + 1, 1).isoformat()

spark = SparkSession.builder.appName(f"clean-taxi-{month}").getOrCreate()
spark.conf.set("spark.sql.sources.partitionOverwriteMode", "dynamic")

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

# replaces only this month's day partitions, so reruns do not duplicate
(clean.repartition("pickup_date").write.mode("overwrite")
      .partitionBy("pickup_date").parquet(f"{root}/clean"))
rejected.coalesce(1).write.mode("overwrite").parquet(f"{root}/rejected/month={month}")

in_month = (F.col("pickup_date") >= F.lit(start)) & (F.col("pickup_date") < F.lit(end))
print("Raw:", raw.count())
print("Clean:", spark.read.parquet(f"{root}/clean").filter(in_month).count())
print("Rejected:", spark.read.parquet(f"{root}/rejected/month={month}").count())