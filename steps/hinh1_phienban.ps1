. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Hinh 1 - Kiem tra phien ban'
Show 'py -3.11 --version';   py -3.11 --version
Show 'java -version';        cmd /c "java -version 2>&1"
Show '$env:JAVA_HOME';       $env:JAVA_HOME
Show 'where.exe java';       where.exe java
Show '.\.venv\Scripts\python.exe -c "import pyspark; print(pyspark.__version__)"'
& $PY -c "import pyspark; print(pyspark.__version__)"
& { py -3.11 --version; cmd /c "java -version 2>&1"; "JAVA_HOME=$env:JAVA_HOME"; & $PY -c "import pyspark; print('pyspark', pyspark.__version__)" } *> logs\versions.txt
Done 'hinh1_phienban'
