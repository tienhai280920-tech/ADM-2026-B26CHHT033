"""LAB 2 (tự viết): tăng bản sao scale_demo 10x -> 15x, ghi số dòng và dung lượng Parquet.
Dữ liệu nhân bản KHÔNG phải dữ liệu thật và không đủ để đánh giá hiệu năng cluster thực."""
import json
from pyspark.sql import functions as F
from common import ROOT, spark_session

def size_mb(p):
    return round(sum(f.stat().st_size for f in p.rglob('*.parquet')) / 1024 / 1024, 3)

spark = spark_session('ADM-Lab2-Scale15')
spark.sparkContext.setLogLevel('ERROR')
try:
    df = spark.read.option('header', True).option('inferSchema', True).csv(str(ROOT / 'data' / 'raw' / 'hour.csv'))
    src = df.count()
    out15 = ROOT / 'lake' / 'scale_demo_15x'
    scaled = (df.crossJoin(spark.range(0, 15).toDF('replica'))
              .withColumn('synthetic_id', F.concat_ws('-', F.col('instant'), F.col('replica'))))
    scaled.repartition(4).write.mode('overwrite').parquet(str(out15))
    rows15 = spark.read.parquet(str(out15)).count()
    rows10 = spark.read.parquet(str(ROOT / 'lake' / 'scale_demo')).count()
    res = {'source_rows': src,
           'x10': {'rows': rows10, 'size_mb': size_mb(ROOT / 'lake' / 'scale_demo'), 'check': rows10 == 10 * src},
           'x15': {'rows': rows15, 'size_mb': size_mb(out15), 'check': rows15 == 15 * src},
           'notice': 'Ban nhan ban (crossJoin) khong phai du lieu that, khong dai dien hieu nang cluster.'}
    print(json.dumps(res, indent=2, ensure_ascii=False))
    (ROOT / 'reports' / 'lab2_scale15.json').write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding='utf-8')
finally:
    spark.stop()
