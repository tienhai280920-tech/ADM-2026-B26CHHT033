"""LAB 3 — E1 (tự viết): so sánh chính sách xử lý hum thiếu trên CÙNG dữ liệu lỗi.

A: hum null → 0.5 (mặc định của lab3_clean.py)
B: bỏ dòng hum thiếu
C: hum null → median học CHỈ trên tập train (chia theo thời gian, event_ts < 2012-09-01)
Các quy tắc khác giữ cố định (dedup instant, bỏ cnt<0, bỏ temp ngoài [0,1]).
Báo số dòng giữ lại, tỷ lệ mất, n_train/n_test, thống kê và histogram hum/cnt.
Kết quả: reports/lab3_e1_missing.json.
"""
import json
from pyspark.sql import functions as F
from common import ROOT, spark_session
from lab3_rules import inject_errors, clean_policy

CUTOFF = '2012-09-01 00:00:00'
BINS = 20

spark = spark_session('ADM-Lab3-E1')
try:
    base = spark.read.parquet(str(ROOT / 'lake' / 'bronze'))
    dirty = inject_errors(base).cache()
    bronze_rows = base.count()
    is_train = F.col('event_ts') < F.to_timestamp(F.lit(CUTOFF))

    # Median chỉ fit trên train (bỏ qua null) — và để đối chiếu, median trên toàn bộ (KHÔNG dùng: leakage).
    valid_hum = dirty.dropDuplicates(['instant']).filter(F.col('hum').isNotNull())
    med_train = valid_hum.filter(is_train).approxQuantile('hum', [0.5], 0.0)[0]
    med_all = valid_hum.approxQuantile('hum', [0.5], 0.0)[0]

    policies = {
        'A_fill_0.5': clean_policy(dirty, 'fill', 0.5),
        'B_drop_missing': clean_policy(dirty, 'drop'),
        'C_fill_train_median': clean_policy(dirty, 'fill', med_train),
    }

    def stats(df, c):
        r = df.agg(F.mean(c).alias('mean'), F.stddev(c).alias('std'),
                   F.expr(f'percentile_approx({c}, 0.5, 100000)').alias('median'),
                   F.min(c).alias('min'), F.max(c).alias('max')).first().asDict()
        return {k: (round(float(v), 4) if v is not None else None) for k, v in r.items()}

    def hist(df, c, lo, hi):
        w = (hi - lo) / BINS
        b = F.least(F.floor((F.col(c) - lo) / w), F.lit(BINS - 1)).cast('int')
        counts = {r['b']: r['n'] for r in df.select(b.alias('b')).groupBy('b').agg(F.count('*').alias('n')).collect()}
        return {'edges': [round(lo + i * w, 4) for i in range(BINS + 1)], 'counts': [int(counts.get(i, 0)) for i in range(BINS)]}

    cnt_max = float(base.agg(F.max('cnt')).first()[0])
    out = {'bronze_rows': bronze_rows, 'dirty_rows': dirty.count(), 'split_cutoff': CUTOFF,
           'median_hum_train_only': round(med_train, 4), 'median_hum_all_rows_NOT_USED': round(med_all, 4),
           'policies': {}}
    # Phân phối gốc (Bronze, chưa chèn lỗi) làm mốc so sánh
    out['reference_bronze'] = {'hum': stats(base, 'hum'), 'cnt': stats(base, 'cnt'),
                               'hist_hum': hist(base, 'hum', 0.0, 1.0), 'hist_cnt': hist(base, 'cnt', 0.0, cnt_max)}
    for name, df in policies.items():
        df = df.cache()
        n = df.count()
        n_train = df.filter(is_train).count()
        out['policies'][name] = {
            'rows_kept': n, 'loss_vs_bronze': bronze_rows - n,
            'loss_rate_pct': round(100.0 * (bronze_rows - n) / bronze_rows, 3),
            'n_train': n_train, 'n_test': n - n_train,
            'rows_hum_exactly_fill': df.filter(F.col('hum') == F.lit(0.5 if name.startswith('A') else med_train)).count()
            if not name.startswith('B') else None,
            'hum': stats(df, 'hum'), 'cnt': stats(df, 'cnt'),
            'hist_hum': hist(df, 'hum', 0.0, 1.0), 'hist_cnt': hist(df, 'cnt', 0.0, cnt_max),
        }
    # Những dòng bị B bỏ đi trông thế nào so với phần còn lại? (kiểm tra thiên lệch)
    miss = dirty.dropDuplicates(['instant']).filter(F.col('hum').isNull() & (F.col('cnt') >= 0) & (F.col('temp') <= 1))
    out['dropped_by_B'] = {'rows': miss.count(), 'cnt': stats(miss, 'cnt'),
                           'share_train': round(miss.filter(is_train).count() / max(miss.count(), 1), 4),
                           'by_hr_top': [r.asDict() for r in miss.groupBy('hr').count().orderBy(F.desc('count'), 'hr').limit(5).collect()]}
    (ROOT / 'reports' / 'lab3_e1_missing.json').write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding='utf-8')
    brief = {k: {kk: v[kk] for kk in ('rows_kept', 'loss_rate_pct', 'n_train', 'n_test', 'rows_hum_exactly_fill')}
             | {'hum_mean': v['hum']['mean'], 'hum_std': v['hum']['std'], 'cnt_mean': v['cnt']['mean']}
             for k, v in out['policies'].items()}
    print(json.dumps({'median_hum_train_only': out['median_hum_train_only'],
                      'median_hum_all_rows_NOT_USED': out['median_hum_all_rows_NOT_USED'],
                      'policies': brief, 'dropped_by_B_cnt_mean': out['dropped_by_B']['cnt']['mean']},
                     ensure_ascii=False, indent=2))
finally:
    spark.stop()
