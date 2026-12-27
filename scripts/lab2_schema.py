"""LAB 2 (tự viết): in schema CSV nguồn và số dòng/cột trước khi nạp Bronze."""
from common import ROOT, spark_session

spark = spark_session('ADM-Lab2-Schema')
spark.sparkContext.setLogLevel('ERROR')
try:
    df = spark.read.option('header', True).option('inferSchema', True).csv(str(ROOT / 'data' / 'raw' / 'hour.csv'))
    df.printSchema()
    print('source_rows =', df.count(), '| source_columns =', len(df.columns))
finally:
    spark.stop()
