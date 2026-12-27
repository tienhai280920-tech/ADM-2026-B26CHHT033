"""LAB 2 — E1 (tự viết): so sánh 2 kịch bản cùng 120 event: 4 file x 30 và 6 file x 20.
Cùng producer (1 file/giây), cùng trigger 1 s, maxFilesPerTrigger=1; thư mục/checkpoint riêng; lặp 3 lần.
Đo: thời gian từ lúc phát file đầu tiên tới khi sink đủ 120 event; độ trễ từng file (ghi file -> batch chứa nó xong);
số event theo batch (đọc từ checkpoint/sources và recentProgress)."""
import csv, json, shutil, statistics, time
from datetime import datetime, timezone
from pyspark.sql.types import StructType, StructField, LongType, IntegerType, DoubleType, StringType
from common import ROOT, spark_session

SCHEMA = StructType([StructField('event_id', LongType()), StructField('event_time', StringType()),
                     StructField('hr', IntegerType()), StructField('temp', DoubleType()),
                     StructField('hum', DoubleType()), StructField('cnt', IntegerType()),
                     StructField('source', StringType())])
EMIT_INTERVAL, REPS = 1.0, 3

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

def ts(s):
    return datetime.strptime(s.replace('Z', '+0000'), '%Y-%m-%dT%H:%M:%S.%f%z').timestamp()

def file_batches(ckpt):
    m = {}
    src = ckpt / 'sources' / '0'
    for f in src.iterdir():
        if f.name.isdigit():
            for line in f.read_text(encoding='utf-8').splitlines()[1:]:
                rec = json.loads(line)
                m[rec['path'].rsplit('/', 1)[-1]] = int(rec['batchId'])
    return m

def run_once(spark, nfiles, per_file, events, rep):
    base = ROOT / 'stream' / f'e1_{nfiles}x{per_file}_r{rep}'
    if base.exists():
        shutil.rmtree(base)
    for d in ('inbox', 'out', 'checkpoint'):
        (base / d).mkdir(parents=True)
    q = (spark.readStream.schema(SCHEMA).option('maxFilesPerTrigger', 1).json(str(base / 'inbox'))
         .writeStream.format('parquet').option('path', str(base / 'out'))
         .option('checkpointLocation', str(base / 'checkpoint')).trigger(processingTime='1 second').start())
    written = {}
    try:
        t0 = time.time()
        for i in range(nfiles):
            name = f'batch_{i:02d}.json'
            tmp = base / f'pending_{i:02d}.tmp'
            with tmp.open('w', encoding='utf-8') as fp:
                for e in events[i*per_file:(i+1)*per_file]:
                    fp.write(json.dumps(e) + '\n')
            tmp.replace(base / 'inbox' / name)
            written[name] = time.time()
            time.sleep(EMIT_INTERVAL)
        q.processAllAvailable()
        progress = {p['batchId']: p for p in q.recentProgress}
    finally:
        q.stop()
    t_end = max(ts(p['timestamp']) + p['durationMs']['triggerExecution'] / 1000
                for p in progress.values() if p['numInputRows'] > 0)
    fb = file_batches(base / 'checkpoint')
    lat = []
    for name, tw in written.items():
        p = progress[fb[name]]
        lat.append(ts(p['timestamp']) + p['durationMs']['triggerExecution'] / 1000 - tw)
    received = spark.read.parquet(str(base / 'out')).count()
    return {'end_to_end_s': round(t_end - t0, 3), 'median_file_latency_s': round(statistics.median(lat), 3),
            'events_per_batch': [p['numInputRows'] for _, p in sorted(progress.items()) if p['numInputRows'] > 0],
            'received_events': received}

spark = spark_session('ADM-Lab2-E1')
spark.sparkContext.setLogLevel('ERROR')
try:
    events = load_events()
    results = []
    for nfiles, per_file in ((4, 30), (6, 20)):
        runs = [run_once(spark, nfiles, per_file, events, r) for r in range(REPS)]
        summary = {'scenario': f'{nfiles}x{per_file}', 'runs': runs,
                   'median_end_to_end_s': round(statistics.median(r['end_to_end_s'] for r in runs), 3),
                   'median_file_latency_s': round(statistics.median(r['median_file_latency_s'] for r in runs), 3)}
        results.append(summary)
        print(f"{summary['scenario']}: end_to_end median={summary['median_end_to_end_s']} s, "
              f"file latency median={summary['median_file_latency_s']} s, "
              f"events/batch={runs[0]['events_per_batch']}, received={[r['received_events'] for r in runs]}")
    out = {'emit_interval_s': EMIT_INTERVAL, 'trigger': '1 second', 'maxFilesPerTrigger': 1, 'reps': REPS,
           'results': results}
    (ROOT / 'reports' / 'lab2_e1_microbatch.json').write_text(json.dumps(out, indent=2), encoding='utf-8')
finally:
    spark.stop()
