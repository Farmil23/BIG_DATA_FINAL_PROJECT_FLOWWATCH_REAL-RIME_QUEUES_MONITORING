"""Modul 8: Spark Structured Streaming (validasi, deduplikasi, agregasi window)."""
import psycopg2
from psycopg2.extras import execute_values
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import StructType, StructField, StringType, IntegerType

def run_sql(sql, rows):
    if not rows:
        return
    conn = psycopg2.connect(host="postgres", dbname="ed", user="ed", password="ed_demo_only")
    with conn, conn.cursor() as c:
        execute_values(c, sql, rows)
    conn.close()

spark = (SparkSession.builder.appName("ed-flowwatch")
         .config("spark.sql.shuffle.partitions", "3")
         .config("spark.sql.session.timeZone", "UTC").getOrCreate())
spark.sparkContext.setLogLevel("WARN")

schema = StructType([
    StructField("event_id", StringType()), StructField("visit_id", StringType()),
    StructField("event_type", StringType()), StructField("event_time", StringType()),
    StructField("triage_level", IntegerType()), StructField("sent_at", StringType())])

raw = (spark.readStream.format("kafka")
       .option("kafka.bootstrap.servers", "kafka:9092")
       .option("subscribe", "ed-events")
       .option("startingOffsets", "earliest").load()
       .select(F.col("value").cast("string").alias("payload")))

parsed = (raw.withColumn("e", F.from_json("payload", schema)).select("payload", "e.*")
          .withColumn("event_time", F.to_timestamp("event_time"))
          .withColumn("sent_at", F.to_timestamp("sent_at")))

ok = F.coalesce(
    F.col("event_id").isNotNull() & F.col("visit_id").isNotNull()
    & F.col("event_time").isNotNull()
    & F.col("event_type").isin("arrival", "triage", "service_start", "departure")
    & (F.col("triage_level").isNull() | F.col("triage_level").between(1, 5)),
    F.lit(False))

def audit(df, batch_id):
    df = df.withColumn("ok", ok).persist()
    bad = [(r.payload,) for r in df.filter(~F.col("ok")).collect()]
    run_sql("INSERT INTO quarantine(payload) VALUES %s", bad)
    total, good = df.count(), df.filter("ok").count()
    if total:
        run_sql("INSERT INTO ingest_log(batch_id, total, valid) VALUES %s "
                "ON CONFLICT (batch_id) DO NOTHING", [(batch_id, total, good)])
    df.unpersist()

COLS = ["event_id", "visit_id", "event_type", "event_time", "triage_level", "sent_at"]

def save_events(df, batch_id):
    run_sql(f"INSERT INTO events({','.join(COLS)}) VALUES %s ON CONFLICT (event_id) DO NOTHING",
            [tuple(r[c] for c in COLS) for r in df.collect()])

def save_windows(df, batch_id):
    run_sql("INSERT INTO arrivals_window(window_start, arrivals) VALUES %s "
            "ON CONFLICT (window_start) DO UPDATE SET arrivals = EXCLUDED.arrivals",
            [(r.window_start, r.arrivals) for r in df.collect()])

dedup = (parsed.filter(ok).withWatermark("event_time", "10 minutes")
         .dropDuplicatesWithinWatermark(["event_id"]))
windows = (dedup.filter("event_type = 'arrival'")
           .groupBy(F.window("event_time", "1 minute")).count()
           .select(F.col("window.start").alias("window_start"), F.col("count").alias("arrivals")))

def start(df, fn, name, mode):
    (df.writeStream.foreachBatch(fn).outputMode(mode).queryName(name)
       .option("checkpointLocation", f"/tmp/chk/{name}")
       .trigger(processingTime="5 seconds").start())

start(parsed, audit, "audit", "append")
start(dedup, save_events, "events", "append")
start(windows, save_windows, "windows", "update")
spark.streams.awaitAnyTermination()
