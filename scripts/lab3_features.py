"""LAB 3 (tự viết): minh họa 4 đặc trưng mới trên Silver và kiểm chứng mã hóa chu kỳ giờ.

- Bảng 5 dòng ví dụ (giờ 23, 0, 7, 12, 17; có ngày cuối tuần và ngày thường).
- Khoảng cách 23h–0h trên trục số nguyên so với trên vòng tròn (hr_sin, hr_cos).
- AVG(cnt) theo is_peak, is_weekend để thấy đặc trưng có tách nhóm hay không.
Kết quả: reports/lab3_features.json.
"""
import json
import math
from pyspark.sql import functions as F
from common import ROOT, spark_session

spark = spark_session('ADM-Lab3-Features')
try:
    df = spark.read.parquet(str(ROOT / 'lake' / 'silver'))
    cols = ['instant', 'dteday', 'weekday', 'hr', 'is_weekend', 'is_peak', 'hr_sin', 'hr_cos', 'cnt']
    picks = [(2, 23), (3, 0), (4, 7), (4, 12), (8, 17)]  # (ngày thứ n của dữ liệu, giờ)
    first = df.select(F.min('dteday')).first()[0]
    rows = []
    for d, h in picks:
        r = (df.filter((F.datediff(F.col('dteday'), F.lit(first)) == d - 1) & (F.col('hr') == h))
               .select(*cols).orderBy('instant').first())
        if r is not None:
            x = r.asDict()
            x['dteday'] = str(x['dteday'])
            x['hr_sin'] = round(x['hr_sin'], 4)
            x['hr_cos'] = round(x['hr_cos'], 4)
            rows.append(x)

    def pt(h):
        a = 2 * math.pi * h / 24
        return math.sin(a), math.cos(a)

    def dist(a, b):
        (x1, y1), (x2, y2) = pt(a), pt(b)
        return round(math.hypot(x1 - x2, y1 - y2), 4)

    by_peak = {str(r['is_peak']): round(r['avg_cnt'], 2) for r in
               df.groupBy('is_peak').agg(F.avg('cnt').alias('avg_cnt')).collect()}
    by_weekend = {str(r['is_weekend']): round(r['avg_cnt'], 2) for r in
                  df.groupBy('is_weekend').agg(F.avg('cnt').alias('avg_cnt')).collect()}
    share = df.agg(F.avg('is_weekend').alias('w'), F.avg('is_peak').alias('p')).first()
    out = {
        'examples': rows,
        'cyclic_distance': {
            'integer_23_vs_0': 23, 'circle_23_vs_0': dist(23, 0),
            'integer_0_vs_1': 1, 'circle_0_vs_1': dist(0, 1),
            'integer_0_vs_12': 12, 'circle_0_vs_12': dist(0, 12)},
        'avg_cnt_by_is_peak': by_peak,
        'avg_cnt_by_is_weekend': by_weekend,
        'share_is_weekend': round(share['w'], 4),
        'share_is_peak': round(share['p'], 4),
    }
    (ROOT / 'reports' / 'lab3_features.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=2))
finally:
    spark.stop()
