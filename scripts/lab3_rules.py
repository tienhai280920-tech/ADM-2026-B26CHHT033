"""LAB 3 (tự viết): quy tắc chất lượng dữ liệu dùng chung cho audit, validate, E1, E2.

- inject_errors(): tạo lỗi có kiểm soát giống hệt scripts/lab3_clean.py (mã có sẵn) để so sánh công bằng.
- RULES: mỗi quy tắc là một biểu thức trả về True khi bản ghi VI PHẠM.
- rule_counts(): đếm vi phạm từng quy tắc + trùng khóa instant.
- clean_policy(): áp dụng cùng chính sách làm sạch, chỉ thay cách xử lý hum thiếu (fill/drop/hằng số học từ train).
"""
import math
from pyspark.sql import functions as F

HUM_FILL_DEFAULT = 0.5


def inject_errors(base):
    """Chèn lỗi y như lab3_clean.py: hum thiếu (instant%97), temp=9.9 (%151), cnt=-5 (%211), nhân đôi (%149)."""
    dirty = (base.withColumn('hum', F.when(F.col('instant') % 97 == 0, F.lit(None).cast('double')).otherwise(F.col('hum')))
             .withColumn('temp', F.when(F.col('instant') % 151 == 0, F.lit(9.9)).otherwise(F.col('temp')))
             .withColumn('cnt', F.when(F.col('instant') % 211 == 0, F.lit(-5)).otherwise(F.col('cnt'))))
    return dirty.unionByName(dirty.filter(F.col('instant') % 149 == 0))


def _between(c, lo, hi):
    return F.col(c).isNull() | (F.col(c) < lo) | (F.col(c) > hi)


# Quy tắc gốc của bài (4) + quy tắc mở rộng E2 (6). Cột null được tính là vi phạm (trừ hum: có rule riêng).
# Lưu dạng hàm (lambda) vì biểu thức Spark chỉ tạo được khi đã có SparkSession.
_RULE_FNS = {
    'null_hum': lambda: F.col('hum').isNull(),
    'bad_temp': lambda: F.col('temp').isNotNull() & ((F.col('temp') < 0) | (F.col('temp') > 1)),
    'bad_cnt': lambda: F.col('cnt').isNotNull() & (F.col('cnt') < 0),
    'null_event_ts': lambda: F.col('event_ts').isNull(),
    # --- mở rộng E2 ---
    'bad_hr': lambda: _between('hr', 0, 23),
    'bad_mnth': lambda: _between('mnth', 1, 12),
    'bad_weekday': lambda: _between('weekday', 0, 6),
    'bad_workingday': lambda: F.col('workingday').isNull() | ~F.col('workingday').isin(0, 1),
    'bad_hum_range': lambda: F.col('hum').isNotNull() & ((F.col('hum') < 0) | (F.col('hum') > 1)),
    'inconsistent_cnt': lambda: F.coalesce(F.col('cnt') != (F.col('casual') + F.col('registered')), F.lit(True)),
}


class _Rules(dict):
    def __getitem__(self, k):
        return _RULE_FNS[k]()


RULES = _Rules({k: None for k in _RULE_FNS})
BASE_RULES = ['null_hum', 'bad_temp', 'bad_cnt', 'null_event_ts']
EXT_RULES = [k for k in RULES if k not in BASE_RULES]


def flag_rules(df, rules=None):
    """Thêm cột v_<rule> (0/1) cho từng bản ghi; dùng cho kiểm thử expected-actual."""
    for name in (rules or RULES):
        df = df.withColumn('v_' + name, F.when(RULES[name], 1).otherwise(0))
    return df


def rule_counts(df, rules=None):
    names = list(rules or RULES)
    agg = df.agg(*[F.sum(F.when(RULES[n], 1).otherwise(0)).alias(n) for n in names]).first().asDict()
    out = {k: int(v or 0) for k, v in agg.items()}
    total = df.count()
    out['duplicate_instant'] = total - df.dropDuplicates(['instant']).count()
    out['rows'] = total
    return out


def add_features(df):
    return (df.withColumn('is_weekend', F.when(F.col('weekday').isin(0, 6), 1).otherwise(0))
              .withColumn('is_peak', F.when(F.col('hr').isin(7, 8, 17, 18), 1).otherwise(0))
              .withColumn('hr_sin', F.sin(F.col('hr') * F.lit(2 * math.pi / 24)))
              .withColumn('hr_cos', F.cos(F.col('hr') * F.lit(2 * math.pi / 24))))


def clean_policy(dirty, missing='fill', fill_value=HUM_FILL_DEFAULT, extended=False):
    """Chính sách của lab3_clean.py; missing='fill' (hum null→fill_value) hoặc 'drop' (bỏ dòng hum thiếu).
    extended=True: loại thêm bản ghi vi phạm các quy tắc mở rộng (hr, mnth, weekday, workingday, consistency)."""
    clean = (dirty.dropDuplicates(['instant'])
             .filter(F.col('cnt') >= 0)
             .filter((F.col('temp') >= 0) & (F.col('temp') <= 1)))
    if missing == 'drop':
        clean = clean.filter(F.col('hum').isNotNull())
    else:
        clean = clean.withColumn('hum', F.when(F.col('hum').isNull(), F.lit(float(fill_value))).otherwise(F.col('hum')))
    clean = clean.filter((F.col('hum') >= 0) & (F.col('hum') <= 1))
    if extended:
        for n in ('bad_hr', 'bad_mnth', 'bad_weekday', 'bad_workingday', 'inconsistent_cnt'):
            clean = clean.filter(~RULES[n])
    return add_features(clean)
