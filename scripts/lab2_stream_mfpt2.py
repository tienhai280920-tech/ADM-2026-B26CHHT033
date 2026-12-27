"""LAB 2 (tự viết): thay maxFilesPerTrigger 1 -> 2; in tiến trình từng micro-batch.
Kịch bản A: producer giống mẫu (4 file x 30 event, cách nhau 2,5 s).
Kịch bản B: 4 file được ghi sẵn trước khi query khởi động.
Dùng thư mục và checkpoint riêng, không đụng vào thư mục của lab2_stream.py."""
import csv, json, shutil, time
from pyspark.sql.types import StructType, StructField, LongType, IntegerType, DoubleType, StringType
from pyspark.sql import functions as F
from common import ROOT, spark_session

SCHEMA = StructType([StructField('event_id', LongType()), StructField('event_time', StringType()),
                     StructField('hr', IntegerType()), StructField('temp', DoubleType()),
                     StructField('hum', DoubleType()), StructField('cnt', IntegerType()),
                     StructField('source', StringType())])

def load_events(n=120):
    out = []
    with (ROOT / 'data' / 'raw' / 'hour.csv').open(newline='', encoding='utf-8') as fp:
        for row in csv.DictReader(fp):
            out.append({'event_id': int(row['instant']), 'event_time': f"{row['dteday']} {int(row['hr']):02d}:00:00",
                        'hr': int(row['hr']), 'temp': float(row['temp']), 'hum': float(row['hum']),
                        'cnt': int(row['cnt']), 'source': 'local_file_replay'})
            if len(out) == n:
                break
    return out

def write_file(base, i, chunk):
    tmp = base / f'pending_{i:02d}.tmp'
    with tmp.open('w', encoding='utf-8') as fp:
        for e in chunk:
            fp.write(json.dumps(e, ensure_ascii=False) + '\n')
    tmp.replace(base / 'inbox' / f'batch_{i:02d}.json')

def run(spark, name, events, prewrite):
    base = ROOT / 'stream' / f'mfpt2_{name}'
    if base.exists():
        shutil.rmtree(base)
    for d in ('inbox', 'out', 'checkpoint'):
        (base / d).mkdir(parents=True)
    chunks = [events[i*30:(i+1)*30] for i in range(4)]
    if prewrite:
        for i, c in enumerate(chunks):
            write_file(base, i, c)
    stream = (spark.readStream.schema(SCHEMA).option('maxFilesPerTrigger', 2).json(str(base / 'inbox'))
              .withColumn('event_ts', F.to_timestamp('event_time', 'yyyy-MM-dd HH:mm:ss')))
    q = (stream.writeStream.format('parquet').option('path', str(base / 'out'))
         .option('checkpointLocation', str(base / 'checkpoint')).trigger(processingTime='2 seconds').start())
    try:
        if not prewrite:
            for i, c in enumerate(chunks):
                write_file(base, i, c)
                time.sleep(2.5)
        q.processAllAvailable()
        batches = [{'batchId': p['batchId'], 'numInputRows': p['numInputRows']}
                   for p in q.recentProgress if p['numInputRows'] > 0]
    finally:
        q.stop()
    received = spark.read.parquet(str(base / 'out')).count()
    print(f'[{name}] maxFilesPerTrigger=2, prewrite={prewrite}')
    for b in batches:
        print(f"  batchId={b['batchId']}: numInputRows={b['numInputRows']} (~{b['numInputRows']//30} file)")
    print(f'  received_events={received}')
    return {'scenario': name, 'prewrite': prewrite, 'batches': batches, 'received_events': received}

spark = spark_session('ADM-Lab2-Stream-MFPT2')
spark.sparkContext.setLogLevel('ERROR')
try:
    ev = load_events()
    res = {'maxFilesPerTrigger': 2, 'trigger': '2 seconds',
           'runs': [run(spark, 'A_producer_2_5s', ev, False), run(spark, 'B_prewritten', ev, True)]}
    (ROOT / 'reports' / 'lab2_stream_mfpt2.json').write_text(json.dumps(res, indent=2), encoding='utf-8')
finally:
    spark.stop()
