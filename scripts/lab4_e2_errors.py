"""LAB 4 — E2 (tự viết): phân tích sai số theo tháng và khung giờ trên tập TEST.

Fit lại LR và RF(15 cây) đúng cấu hình lab4_models.py; tính RMSE/MAE và sai số trung bình (bias = pred - cnt)
theo mnth và theo khung giờ; so với baseline mean train. Kết quả: reports/lab4_e2_errors.json.
"""
import json
from pyspark.sql import functions as F
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from common import ROOT, spark_session
from lab4_common import FEATURES, load_split, assemble

ORDER = ['00-05h', '06-09h', '10-15h', '16-19h', '20-23h']


def bands():  # tạo biểu thức sau khi đã có SparkSession
    return (F.when(F.col('hr').between(0, 5), ORDER[0]).when(F.col('hr').between(6, 9), ORDER[1])
             .when(F.col('hr').between(10, 15), ORDER[2]).when(F.col('hr').between(16, 19), ORDER[3])
             .otherwise(ORDER[4]))

spark = spark_session('ADM-Lab4-E2-Errors')
try:
    train_raw, test_raw, cutoff = load_split(spark)
    tr, te = assemble(train_raw, FEATURES), assemble(test_raw, FEATURES)
    mean_tr = train_raw.agg(F.avg('cnt')).first()[0]
    lr = LinearRegression(featuresCol='features', labelCol='cnt', maxIter=40, regParam=.1).fit(tr)
    rf = RandomForestRegressor(featuresCol='features', labelCol='cnt', numTrees=15, maxDepth=6, seed=42).fit(tr)
    p = (lr.transform(te).select('instant', 'mnth', 'hr', 'cnt', F.col('prediction').alias('p_lr'))
         .join(rf.transform(te).select('instant', F.col('prediction').alias('p_rf')), 'instant')
         .withColumn('p_base', F.lit(mean_tr)).withColumn('band', bands())).cache()

    def agg(key):
        exprs = [F.count('*').alias('n'), F.round(F.avg('cnt'), 2).alias('mean_cnt')]
        for m in ('lr', 'rf', 'base'):
            e = F.col('p_' + m) - F.col('cnt')
            exprs += [F.round(F.sqrt(F.avg(e * e)), 2).alias(f'rmse_{m}'), F.round(F.avg(F.abs(e)), 2).alias(f'mae_{m}'),
                      F.round(F.avg(e), 2).alias(f'bias_{m}')]
        return [r.asDict() for r in p.groupBy(key).agg(*exprs).orderBy(key).collect()]

    by_band = agg('band')  # nhãn 00-05h... sắp xếp đúng thứ tự chữ
    out = {'test_period': list(test_raw.agg(F.date_format(F.min('event_ts'), 'yyyy-MM-dd HH:mm'),
                                               F.date_format(F.max('event_ts'), 'yyyy-MM-dd HH:mm')).first()),
           'n_test': p.count(), 'train_mean_cnt': round(mean_tr, 2),
           'by_month': agg('mnth'), 'by_hour_band': by_band}
    (ROOT / 'reports' / 'lab4_e2_errors.json').write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
    print('test period:', out['test_period'], ' n_test =', out['n_test'])
    for title, rows, k in (('THEO THANG', out['by_month'], 'mnth'), ('THEO KHUNG GIO', by_band, 'band')):
        print(f"\n{title}\n{k:>12s} {'n':>5s} {'mean_cnt':>9s} {'rmse_lr':>8s} {'rmse_rf':>8s} {'rmse_base':>9s} {'bias_rf':>8s}")
        for r in rows:
            print(f"{str(r[k]):>12s} {r['n']:5d} {r['mean_cnt']:9.2f} {r['rmse_lr']:8.2f} {r['rmse_rf']:8.2f} {r['rmse_base']:9.2f} {r['bias_rf']:8.2f}")
finally:
    spark.stop()
