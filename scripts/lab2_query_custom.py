"""LAB 2 (tự viết): truy vấn Spark SQL tự chỉnh sửa trên Bronze — AVG(cnt) theo hr và theo weathersit."""
import json
from common import ROOT, spark_session

spark = spark_session('ADM-Lab2-SQL-Custom')
spark.sparkContext.setLogLevel('ERROR')
try:
    spark.read.parquet(str(ROOT / 'lake' / 'bronze')).createOrReplaceTempView('bike_bronze')
    sql_hr = ('SELECT hr, COUNT(*) AS n, ROUND(AVG(cnt), 2) AS avg_cnt '
              'FROM bike_bronze GROUP BY hr ORDER BY hr')
    sql_ws = ('SELECT weathersit, COUNT(*) AS n, ROUND(AVG(cnt), 2) AS avg_cnt '
              'FROM bike_bronze GROUP BY weathersit ORDER BY avg_cnt DESC')
    print('SQL 1:', sql_hr)
    by_hr = spark.sql(sql_hr)
    by_hr.show(24, truncate=False)
    print('SQL 2:', sql_ws)
    by_ws = spark.sql(sql_ws)
    by_ws.show(truncate=False)
    hr_rows = [r.asDict() for r in by_hr.collect()]
    ws_rows = [r.asDict() for r in by_ws.collect()]
    top_hr = max(hr_rows, key=lambda r: r['avg_cnt'])
    top_ws = max(ws_rows, key=lambda r: r['avg_cnt'])
    print(f"Nhom AVG(cnt) lon nhat: hr={top_hr['hr']} ({top_hr['avg_cnt']}), weathersit={top_ws['weathersit']} ({top_ws['avg_cnt']})")
    out = {'sql_hr': sql_hr, 'sql_weathersit': sql_ws, 'by_hr': hr_rows, 'by_weathersit': ws_rows,
           'top_hr': top_hr, 'top_weathersit': top_ws}
    (ROOT / 'reports' / 'lab2_query_custom.json').write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
finally:
    spark.stop()
