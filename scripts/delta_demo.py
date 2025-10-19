from pyspark.sql import SparkSession
from pyspark.sql import Row

# --- Spark Session configured for Delta Lake + MinIO ---
spark = (
    SparkSession.builder.appName("DeltaMinioDemo")
    .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
    .config("spark.sql.catalog.spark_catalog",
            "org.apache.spark.sql.delta.catalog.DeltaCatalog")
    .config("spark.hadoop.fs.s3a.endpoint", "http://minio:9000")
    .config("spark.hadoop.fs.s3a.access.key", "minioadmin")
    .config("spark.hadoop.fs.s3a.secret.key", "minioadmin")
    .config("spark.hadoop.fs.s3a.path.style.access", "true")
    .config("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    .config("spark.hadoop.fs.s3a.connection.timeout", 60000)           # integer, ms
    .config("spark.hadoop.fs.s3a.connection.establish.timeout", 60000) # integer, ms
    .config("spark.hadoop.fs.s3a.socket.timeout", 60000)               # integer, ms
    .config("spark.hadoop.fs.s3a.attempts.maximum", 3)
    .config("spark.delta.logStore.class", "org.apache.spark.sql.delta.storage.S3SingleDriverLogStore")
    .getOrCreate()
)

# --- Target bucket + Delta table path ---
bucket = "delta-demo-bucket"
delta_path = f"s3a://{bucket}/people_delta"

print("✅ Starting Delta Lake demo...")

# --- Sample data ---
data = [Row(name="Alice", age=29), Row(name="Bob", age=35), Row(name="Eve", age=42)]
df = spark.createDataFrame(data)

# --- Write data to MinIO as Delta table ---
print(f"💾 Writing Delta table to {delta_path}")
df.write.format("delta").mode("overwrite").save(delta_path)

# --- Read back the Delta table ---
print("📖 Reading back the Delta table:")
df2 = spark.read.format("delta").load(delta_path)
df2.show()

print("✅ Done! Check MinIO UI to see your bucket and data files.")

spark.stop()