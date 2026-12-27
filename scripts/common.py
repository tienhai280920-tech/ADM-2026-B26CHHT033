"""Cấu hình Spark local chung cho bốn bài thực hành ADM."""
from pathlib import Path
import os
import sys
from pyspark.sql import SparkSession

ROOT = Path(__file__).resolve().parents[1]


WINFS_JAR = ROOT / 'tools' / 'adm-winfs.jar'


def _use_winfs() -> bool:
    # Windows không có winutils.exe: dùng adapter tự viết (tools/winfs) để Hadoop bỏ qua thao tác quyền file.
    return (os.name == 'nt' or os.environ.get('ADM_WINFS') == '1') and WINFS_JAR.exists()


def spark_session(name: str) -> SparkSession:
    os.environ.setdefault('SPARK_LOCAL_IP', '127.0.0.1')
    os.environ['PYSPARK_PYTHON'] = sys.executable
    os.environ['PYSPARK_DRIVER_PYTHON'] = sys.executable
    builder = (SparkSession.builder.appName(name)
               .master('local[2]')
               .config('spark.sql.shuffle.partitions', '4')
               .config('spark.default.parallelism', '2')
               .config('spark.driver.memory', '2g')
               .config('spark.sql.session.timeZone', 'UTC'))
    if _use_winfs():
        builder = (builder
                   .config('spark.driver.extraClassPath', str(WINFS_JAR))
                   .config('spark.hadoop.fs.file.impl', 'adm.fs.WinLocalFileSystem')
                   .config('spark.hadoop.fs.file.impl.disable.cache', 'true')
                   .config('spark.hadoop.fs.AbstractFileSystem.file.impl', 'adm.fs.WinLocalFs')
                   .config('spark.sql.streaming.checkpointFileManagerClass',
                           'org.apache.spark.sql.execution.streaming.FileSystemBasedCheckpointFileManager'))
    return builder.getOrCreate()


def ensure_dirs():
    for d in ('data/raw', 'lake', 'reports', 'models'):
        (ROOT / d).mkdir(parents=True, exist_ok=True)
