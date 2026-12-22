import sys

from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("HealthStream counts").getOrCreate()
print("Spark", spark.version, "master", spark.sparkContext.master)
frame = spark.read.option("header", True).option("mode", "FAILFAST").csv(sys.argv[1])
frame.createOrReplaceTempView("inventory")
counts = spark.sql("""
SELECT alarm_type, label, count(*) AS recordings
FROM inventory
GROUP BY alarm_type, label
""")
counts.explain()
counts.write.parquet(sys.argv[2])
# Only ten aggregate rows cross the driver boundary.
for row in (
    spark.read.parquet(sys.argv[2]).orderBy("alarm_type", "label").toLocalIterator()
):
    print("COUNT", *row, sep=",")
spark.stop()
