"""LAB 3 — E2 (tự viết): kiểm thử quy tắc chất lượng với dữ liệu thử có lỗi BIẾT TRƯỚC.

Lấy 14 bản ghi thật từ Bronze, sửa có chủ đích từng bản ghi (mỗi bản ghi một lỗi, có cả ca biên hợp lệ),
thêm 1 bản trùng instant. So sánh expected–actual cho:
  (1) cờ vi phạm của từng quy tắc trên từng dòng;
  (2) tập instant được GIỮ LẠI sau clean_policy(extended=True) — để chắc ca biên hợp lệ không bị loại.
Kết quả: reports/lab3_e2_tests.json; thoát mã 1 nếu có ca sai.
"""
import json
import sys
from pyspark.sql import functions as F
from common import ROOT, spark_session
from lab3_rules import RULES, flag_rules, clean_policy

# (mã ca, mô tả, các thay đổi cột, tập quy tắc KỲ VỌNG bị vi phạm, kỳ vọng giữ lại sau clean)
CASES = [
    ('T01', 'hợp lệ (gốc)', {}, set(), True),
    ('T02', 'biên hợp lệ hr=23, mnth=12, workingday=1, temp=1, hum=0', {'hr': 23, 'mnth': 12, 'workingday': 1, 'temp': 1.0, 'hum': 0.0}, set(), True),
    ('T03', 'biên hợp lệ hr=0, mnth=1, weekday=0, temp=0, hum=1', {'hr': 0, 'mnth': 1, 'weekday': 0, 'temp': 0.0, 'hum': 1.0}, set(), True),
    ('T04', 'hr=24', {'hr': 24}, {'bad_hr'}, False),
    ('T05', 'hr=-1', {'hr': -1}, {'bad_hr'}, False),
    ('T06', 'mnth=13', {'mnth': 13}, {'bad_mnth'}, False),
    ('T07', 'mnth=0', {'mnth': 0}, {'bad_mnth'}, False),
    ('T08', 'workingday=2', {'workingday': 2}, {'bad_workingday'}, False),
    ('T09', 'weekday=7', {'weekday': 7}, {'bad_weekday'}, False),
    ('T10', 'cnt = casual+registered+1', {'cnt': 'cnt+1'}, {'inconsistent_cnt'}, False),
    ('T11', 'hum=1.2', {'hum': 1.2}, {'bad_hum_range'}, False),
    ('T12', 'hum=null (được điền, vẫn giữ)', {'hum': None}, {'null_hum'}, True),
    ('T13', 'temp=9.9', {'temp': 9.9}, {'bad_temp'}, False),
    ('T14', 'cnt=-5', {'cnt': -5}, {'bad_cnt', 'inconsistent_cnt'}, False),
]
DUP_OF = 'T01'

spark = spark_session('ADM-Lab3-E2-Tests')
try:
    base = spark.read.parquet(str(ROOT / 'lake' / 'bronze'))
    sample = base.filter(F.col('instant').between(1001, 1000 + len(CASES))).orderBy('instant').collect()
    ids = [r['instant'] for r in sample]
    case_of = {}
    parts = []
    for (code, desc, changes, exp, keep), inst in zip(CASES, ids):
        case_of[inst] = code
        df = base.filter(F.col('instant') == inst)
        for c, v in changes.items():
            if v == 'cnt+1':
                df = df.withColumn('cnt', F.col('casual') + F.col('registered') + 1)
            elif v is None:
                df = df.withColumn(c, F.lit(None).cast(df.schema[c].dataType))
            else:
                df = df.withColumn(c, F.lit(v).cast(df.schema[c].dataType))
        parts.append(df.withColumn('case_id', F.lit(code)))
    test = parts[0]
    for p in parts[1:]:
        test = test.unionByName(p)
    dup_inst = ids[0]
    test = test.unionByName(parts[0].withColumn('case_id', F.lit('T15')))  # T15: trùng instant với T01

    flagged = flag_rules(test).collect()
    rule_names = list(RULES)
    rows = []
    errors = 0
    expected_of = {c[0]: c[3] for c in CASES}
    expected_of['T15'] = set()  # từng dòng hợp lệ; trùng được bắt ở bước dedup
    for r in sorted(flagged, key=lambda x: x['case_id']):
        actual = {n for n in rule_names if r['v_' + n] == 1}
        exp = expected_of[r['case_id']]
        ok = actual == exp
        errors += (not ok)
        rows.append({'case': r['case_id'], 'instant': r['instant'], 'expected': sorted(exp), 'actual': sorted(actual), 'ok': ok})

    dup_detected = test.count() - test.dropDuplicates(['instant']).count()
    dup_ok = dup_detected == 1
    errors += (not dup_ok)

    kept = {case_of[r['instant']] for r in clean_policy(test, 'fill', extended=True).select('instant').collect()}
    exp_kept = {c[0] for c in CASES if c[4]}
    keep_ok = kept == exp_kept
    errors += (not keep_ok)

    out = {
        'cases': len(rows), 'rules_tested': rule_names,
        'per_row': rows,
        'duplicate_check': {'expected': 1, 'actual': dup_detected, 'ok': dup_ok},
        'kept_after_clean': {'expected': sorted(exp_kept), 'actual': sorted(kept), 'ok': keep_ok},
        'failures': errors, 'passed': errors == 0,
    }
    (ROOT / 'reports' / 'lab3_e2_tests.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"{'case':5} {'expected':32} {'actual':32} ok")
    for x in rows:
        print(f"{x['case']:5} {','.join(x['expected']) or '-':32} {','.join(x['actual']) or '-':32} {x['ok']}")
    print('duplicate_check:', out['duplicate_check'])
    print('kept_after_clean:', out['kept_after_clean'])
    print('PASSED' if out['passed'] else f'FAILED ({errors})')
    if errors:
        sys.exit(1)
finally:
    spark.stop()
