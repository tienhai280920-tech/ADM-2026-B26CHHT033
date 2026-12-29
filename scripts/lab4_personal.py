"""LAB 4 — điều chỉnh bắt buộc (tự viết).

(1) Random Forest numTrees = 8 / 15 / 25 (maxDepth=6, seed=42), đo thời gian fit (median 3 lần) và RMSE/MAE/R².
(2) Bỏ biến: so sánh bộ 16 feature gốc với (a) bỏ atemp, (b) bỏ hr_sin + hr_cos, cho cả LR và RF(15 cây).
Cùng split thời gian với lab4_models.py. Kết quả: reports/lab4_personal.json.
"""
import json
import statistics
import time
from pyspark.ml.regression import LinearRegression, RandomForestRegressor
from common import ROOT, spark_session
from lab4_common import FEATURES, load_split, assemble, metrics

spark = spark_session('ADM-Lab4-Personal')
try:
    train_raw, test_raw, cutoff = load_split(spark)
    train_raw = train_raw.cache(); test_raw = test_raw.cache()
    out = {'n_train': train_raw.count(), 'n_test': test_raw.count(), 'epoch_split_cutoff': cutoff}

    tr, te = assemble(train_raw, FEATURES).cache(), assemble(test_raw, FEATURES).cache()
    tr.count(); te.count()
    # Khởi động (warm-up) 1 lần để lần đo đầu không chịu chi phí JIT/khởi tạo của JVM.
    RandomForestRegressor(featuresCol='features', labelCol='cnt', numTrees=15, maxDepth=6, seed=42).fit(tr)
    rows = []
    for k in (8, 15, 25):
        times = []
        for _ in range(3):
            t0 = time.perf_counter()
            model = RandomForestRegressor(featuresCol='features', labelCol='cnt', numTrees=k, maxDepth=6, seed=42).fit(tr)
            times.append(time.perf_counter() - t0)
        m = metrics(model.transform(te))
        rows.append({'numTrees': k, 'fit_s_runs': [round(t, 3) for t in times],
                     'fit_s_median': round(statistics.median(times), 3), **{x: round(v, 4) for x, v in m.items()}})
        print(f"numTrees={k:2d}  fit_median={rows[-1]['fit_s_median']:.3f}s  rmse={m['rmse']:.3f}  mae={m['mae']:.3f}  r2={m['r2']:.4f}")
    out['numtrees'] = rows

    variants = {'full_16': FEATURES,
                'drop_atemp': [f for f in FEATURES if f != 'atemp'],
                'drop_hr_sin_cos': [f for f in FEATURES if f not in ('hr_sin', 'hr_cos')]}
    abl = []
    for name, feats in variants.items():
        a, b = assemble(train_raw, feats), assemble(test_raw, feats)
        for mname, est in (('linear_regression', LinearRegression(featuresCol='features', labelCol='cnt', maxIter=40, regParam=.1)),
                           ('random_forest', RandomForestRegressor(featuresCol='features', labelCol='cnt', numTrees=15, maxDepth=6, seed=42))):
            m = metrics(est.fit(a).transform(b))
            abl.append({'variant': name, 'n_features': len(feats), 'model': mname, **{x: round(v, 4) for x, v in m.items()}})
            print(f"{name:16s} {mname:18s} rmse={m['rmse']:.3f}  mae={m['mae']:.3f}  r2={m['r2']:.4f}")
    out['feature_ablation'] = abl
    (ROOT / 'reports' / 'lab4_personal.json').write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
finally:
    spark.stop()
