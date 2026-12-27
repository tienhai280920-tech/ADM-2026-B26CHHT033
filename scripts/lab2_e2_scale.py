"""LAB 2 — E2 (tự viết): so sánh 1x, 5x, 10x dữ liệu (nhân bản bằng crossJoin) với cùng truy vấn tổng hợp.
Đo số dòng, dung lượng Parquet, thời gian truy vấn (1 lần khởi động + 3 lần đo, lấy median).
Bản sao không phải mẫu độc lập và máy local không phải cluster thực."""
import json, statistics, time
from pyspark.sql import functions as F
from common import ROOT, spark_session

def size_mb(p):
    return round(sum(f.stat().st_size for f in p.rglob('*.parquet')) / 1024 / 1024, 3)

spark = spark_session('ADM-Lab2-E2')
spark.sparkContext.setLogLevel('ERROR')
try:
    src = spark.read.parquet(str(ROOT / 'lake' / 'bronze'))
    results = []
    for k in (1, 5, 10):
        path = ROOT / 'lake' / 'e2_scale' / f'x{k}'
        (src.crossJoin(spark.range(0, k).toDF('replica')).repartition(4)
            .write.mode('overwrite').parquet(str(path)))
        def query():
            df = spark.read.parquet(str(path))
            return (df.groupBy('yr', 'mnth').agg(F.avg('cnt').alias('avg_cnt'), F.count('*').alias('n'))
                      .orderBy('yr', 'mnth').collect())
        query()
        times = []
        for _ in range(3):
            t = time.perf_counter(); rows = query(); times.append(time.perf_counter() - t)
        n = spark.read.parquet(str(path)).count()
        r = {'scale': f'{k}x', 'rows': n, 'size_mb': size_mb(path), 'groups': len(rows),
             'times_s': [round(x, 3) for x in times], 'median_s': round(statistics.median(times), 3)}
        results.append(r)
        print(json.dumps(r))
    (ROOT / 'reports' / 'lab2_e2_scale.json').write_text(json.dumps({'query': 'groupBy(yr,mnth).agg(avg(cnt),count)',
        'results': results}, indent=2), encoding='utf-8')
finally:
    spark.stop()
