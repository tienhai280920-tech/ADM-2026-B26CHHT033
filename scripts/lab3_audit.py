"""LAB 3 (tự viết): audit chất lượng TRƯỚC làm sạch.

Đếm từng nhóm lỗi trên (1) Bronze gốc và (2) bản lỗi trong RAM (cùng cách chèn lỗi như lab3_clean.py),
đếm số bản ghi dính >=1 lỗi (vì các nhóm lỗi giao nhau) và kiểm tra consistency cnt = casual + registered.
Kết quả: reports/lab3_audit.json.
"""
import json
from pyspark.sql import functions as F
from common import ROOT, spark_session
from lab3_rules import inject_errors, rule_counts, RULES

spark = spark_session('ADM-Lab3-Audit')
try:
    base = spark.read.parquet(str(ROOT / 'lake' / 'bronze'))
    dirty = inject_errors(base)

    bronze_audit = rule_counts(base)
    dirty_audit = rule_counts(dirty)

    # Số bản ghi (theo instant) dính ít nhất một lỗi của 4 nhóm chèn -> cho thấy các nhóm giao nhau.
    any_err = (F.col('hum').isNull() | RULES['bad_temp'] | RULES['bad_cnt'])
    err_ids = dirty.filter(any_err).select('instant').distinct().count()
    dup_ids = dirty.groupBy('instant').count().filter('count > 1').select('instant')
    err_or_dup = (dirty.filter(any_err).select('instant').union(dup_ids).distinct().count())
    overlap = {
        'missing_and_dup': dirty.filter(F.col('hum').isNull() & (F.col('instant') % 149 == 0)).select('instant').distinct().count(),
        'missing_and_bad_temp': dirty.filter(F.col('hum').isNull() & RULES['bad_temp']).select('instant').distinct().count(),
        'bad_temp_and_bad_cnt': dirty.filter(RULES['bad_temp'] & RULES['bad_cnt']).select('instant').distinct().count(),
    }
    sum_of_groups = (dirty_audit['null_hum'] + dirty_audit['bad_temp'] + dirty_audit['bad_cnt'] + dirty_audit['duplicate_instant'])

    out = {
        'bronze_rows': bronze_audit['rows'],
        'bronze_audit': bronze_audit,
        'dirty_rows': dirty_audit['rows'],
        'dirty_audit': dirty_audit,
        'distinct_instant_with_injected_value_error': err_ids,
        'distinct_instant_with_any_error_or_dup': err_or_dup,
        'sum_of_group_counts': sum_of_groups,
        'overlap_examples': overlap,
        'note': 'Các nhóm lỗi giao nhau: tổng số lỗi theo nhóm không bằng số bản ghi bị loại. '
                'inconsistent_cnt trên bản lỗi chỉ do cnt=-5 được chèn; Bronze gốc nhất quán.'
    }
    (ROOT / 'reports' / 'lab3_audit.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(out, ensure_ascii=False, indent=2))
finally:
    spark.stop()
