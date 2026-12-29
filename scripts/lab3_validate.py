"""LAB 3: kiểm tra tự động sau làm sạch; đầu ra pass/fail rõ ràng.

Sửa đổi cá nhân (B26CHHT033): giữ nguyên 5 kiểm tra gốc, bổ sung 6 quy tắc mở rộng lấy từ
scripts/lab3_rules.py (hr 0–23, mnth 1–12, weekday 0–6, workingday ∈ {0,1}, hum trong [0,1],
cnt = casual + registered), kiểm tra Silver ≤ Bronze, và kiểm tra lại đúng công thức 4 đặc trưng mới.
"""
import json
import math
from pyspark.sql import functions as F
from common import ROOT, spark_session
from lab3_rules import rule_counts, EXT_RULES

spark=spark_session('ADM-Lab3-Validate')
try:
    df=spark.read.parquet(str(ROOT/'lake'/'silver'))
    bronze_rows=spark.read.parquet(str(ROOT/'lake'/'bronze')).count()
    checks={
      'rows':df.count(),
      'duplicate_instant':df.count()-df.dropDuplicates(['instant']).count(),
      'null_hum':df.filter(F.col('hum').isNull()).count(),
      'bad_temp':df.filter((F.col('temp')<0)|(F.col('temp')>1)).count(),
      'bad_cnt':df.filter(F.col('cnt')<0).count(),
      'null_event_ts':df.filter(F.col('event_ts').isNull()).count()
    }
    # --- quy tắc mở rộng (E2) ---
    ext=rule_counts(df, EXT_RULES)
    for k in EXT_RULES:
        checks[k]=ext[k]
    # --- kiểm tra công thức đặc trưng mới ---
    tol=1e-9
    checks['bad_is_weekend']=df.filter(F.col('is_weekend')!=F.when(F.col('weekday').isin(0,6),1).otherwise(0)).count()
    checks['bad_is_peak']=df.filter(F.col('is_peak')!=F.when(F.col('hr').isin(7,8,17,18),1).otherwise(0)).count()
    checks['bad_hr_cyclic']=df.filter((F.abs(F.col('hr_sin')**2+F.col('hr_cos')**2-1)>1e-6) |
                                      (F.abs(F.col('hr_sin')-F.sin(F.col('hr')*F.lit(2*math.pi/24)))>tol)).count()
    checks['silver_le_bronze']=int(checks['rows']>bronze_rows)  # 0 = đạt
    checks['bronze_rows']=bronze_rows
    skip=('rows','passed','bronze_rows')
    checks['passed']=(checks['rows']>0 and all(v==0 for k,v in checks.items() if k not in skip))
    (ROOT/'reports'/'lab3_validation.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print(json.dumps(checks,indent=2))
    if not checks['passed']:
        raise AssertionError('Silver chưa đạt tiêu chí chất lượng')
finally:
    spark.stop()
