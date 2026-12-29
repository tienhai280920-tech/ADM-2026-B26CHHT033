"""LAB 4 (tự viết): dùng chung cho các thí nghiệm cá nhân/E1/E2 — CÙNG split thời gian với lab4_models.py."""
from pyspark.sql import functions as F
from pyspark.ml.feature import VectorAssembler
from pyspark.ml.evaluation import RegressionEvaluator
from common import ROOT

FEATURES = ['hr', 'weekday', 'mnth', 'season', 'holiday', 'workingday', 'weathersit',
            'temp', 'atemp', 'hum', 'windspeed', 'yr', 'is_weekend', 'is_peak', 'hr_sin', 'hr_cos']


def load_split(spark):
    """Đọc Silver, chia theo thời gian: 80% đầu (epoch <= quantile 0.8) là train, phần còn lại là test."""
    df = spark.read.parquet(str(ROOT / 'lake' / 'silver')).withColumn('epoch', F.unix_timestamp('event_ts'))
    cutoff = df.approxQuantile('epoch', [0.8], 0.001)[0]
    return df.filter(F.col('epoch') <= cutoff), df.filter(F.col('epoch') > cutoff), cutoff


def assemble(df, features):
    return VectorAssembler(inputCols=features, outputCol='features', handleInvalid='skip').transform(df)


def metrics(preds, label='cnt'):
    return {m: float(RegressionEvaluator(labelCol=label, predictionCol='prediction', metricName=m).evaluate(preds))
            for m in ('rmse', 'mae', 'r2')}
