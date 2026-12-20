"""E1: so sánh local[1] và local[2] trên cùng workload (chạy mỗi master trong một tiến trình riêng)."""
import json, os, statistics, sys, time
from pathlib import Path
from pyspark.sql import SparkSession, functions as F

ROOT = Path(__file__).resolve().parents[1]
master = sys.argv[1] if len(sys.argv) > 1 else 'local[2]'
N, RUNS = 200_000_000, 3
os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
os.environ['PYSPARK_PYTHON'] = sys.executable
spark = (SparkSession.builder.appName(f'ADM-Lab1-E1-{master}').master(master)
         .config('spark.sql.shuffle.partitions', '4').config('spark.driver.memory', '2g')
         .config('spark.sql.session.timeZone', 'UTC').getOrCreate())
spark.sparkContext.setLogLevel('ERROR')

def workload():
    df = spark.range(0, N).withColumn('g', F.col('id') % 100).withColumn('x', F.sqrt(F.col('id').cast('double')))
    return df.groupBy('g').agg(F.sum('x').alias('s'), F.count('*').alias('c')).collect(), df.rdd.getNumPartitions()

try:
    workload()  # khởi động (warm-up), không tính
    times = []
    for _ in range(RUNS):
        t0 = time.perf_counter(); rows, parts = workload(); times.append(time.perf_counter() - t0)
    res = {'master': master, 'rows': N, 'partitions': parts, 'groups': len(rows),
           'times_s': [round(t, 3) for t in times], 'median_s': round(statistics.median(times), 3),
           'cpu_count': os.cpu_count()}
    out = ROOT / 'reports' / f"lab1_e1_{master.replace('[','').replace(']','')}.json"
    out.write_text(json.dumps(res, indent=2), encoding='utf-8')
    print(json.dumps(res))
finally:
    spark.stop()
