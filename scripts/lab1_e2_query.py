"""E2: nhu cầu thuê trung bình theo giờ vào ngày làm việc (filter + groupBy/agg + orderBy)."""
import json
from common import ROOT, spark_session
from pyspark.sql import functions as F

spark = spark_session('ADM-Lab1-E2-Query')
spark.sparkContext.setLogLevel('ERROR')
try:
    df = spark.read.csv(str(ROOT / 'data/raw/hour.csv'), header=True, inferSchema=True)
    q = (df.filter(F.col('workingday') == 1)
           .groupBy('hr')
           .agg(F.round(F.avg('cnt'), 2).alias('avg_cnt'), F.count('*').alias('n_hours'),
                F.max('cnt').alias('max_cnt'))
           .orderBy('hr'))
    q.show(24)
    rows = [r.asDict() for r in q.collect()]
    (ROOT / 'reports' / 'lab1_e2_workingday_hour.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
finally:
    spark.stop()
