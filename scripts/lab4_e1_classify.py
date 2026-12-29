"""LAB 4 — E1 (tự viết): phân loại nhị phân 'giờ đông khách' = cnt > percentile 75% tính TRÊN TRAIN.

So sánh Logistic Regression, Random Forest Classifier và baseline luôn đoán lớp 0; F1/precision/recall/accuracy
trên test theo thời gian (cùng split với lab4_models.py). Kết quả: reports/lab4_e1_classify.json.
"""
import json
from pyspark.sql import functions as F
from pyspark.ml.classification import LogisticRegression, RandomForestClassifier
from pyspark.ml.feature import StandardScaler
from common import ROOT, spark_session
from lab4_common import FEATURES, load_split, assemble

spark = spark_session('ADM-Lab4-E1-Classify')
try:
    train_raw, test_raw, cutoff = load_split(spark)
    p75 = train_raw.approxQuantile('cnt', [0.75], 0.0)[0]   # ngưỡng chỉ học từ train
    lab = lambda d: d.withColumn('label', (F.col('cnt') > F.lit(p75)).cast('double'))
    tr, te = assemble(lab(train_raw), FEATURES), assemble(lab(test_raw), FEATURES)
    scaler = StandardScaler(inputCol='features', outputCol='scaled', withMean=True, withStd=True).fit(tr)  # fit trên train
    tr, te = scaler.transform(tr).cache(), scaler.transform(te).cache()

    def score(pred):
        c = pred.groupBy('label', 'prediction').count().collect()
        g = {(r['label'], r['prediction']): r['count'] for r in c}
        tp, fp = g.get((1.0, 1.0), 0), g.get((0.0, 1.0), 0)
        fn, tn = g.get((1.0, 0.0), 0), g.get((0.0, 0.0), 0)
        prec = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
        return {'tp': tp, 'fp': fp, 'fn': fn, 'tn': tn, 'precision': round(prec, 4), 'recall': round(rec, 4),
                'f1': round(f1, 4), 'accuracy': round((tp + tn) / (tp + fp + fn + tn), 4)}

    res = {}
    res['baseline_always_0'] = score(te.withColumn('prediction', F.lit(0.0)))
    lr = LogisticRegression(featuresCol='scaled', labelCol='label', maxIter=100, regParam=0.01).fit(tr)
    res['logistic_regression'] = score(lr.transform(te))
    rf = RandomForestClassifier(featuresCol='features', labelCol='label', numTrees=30, maxDepth=8, seed=42).fit(tr)
    res['random_forest_classifier'] = score(rf.transform(te))
    out = {'threshold_p75_train': p75,
           'positive_rate_train': round(tr.agg(F.avg('label')).first()[0], 4),
           'positive_rate_test': round(te.agg(F.avg('label')).first()[0], 4),
           'n_train': tr.count(), 'n_test': te.count(), 'results': res}
    (ROOT / 'reports' / 'lab4_e1_classify.json').write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"threshold p75(train) = {p75}; positive rate train={out['positive_rate_train']} test={out['positive_rate_test']}")
    print(f"{'model':26s} {'precision':>9s} {'recall':>7s} {'f1':>7s} {'acc':>7s}   tp/fp/fn/tn")
    for k, v in res.items():
        print(f"{k:26s} {v['precision']:9.4f} {v['recall']:7.4f} {v['f1']:7.4f} {v['accuracy']:7.4f}   {v['tp']}/{v['fp']}/{v['fn']}/{v['tn']}")
finally:
    spark.stop()
