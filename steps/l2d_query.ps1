. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Buoc 3: Spark SQL va partition pruning'
Show '.\.venv\Scripts\python.exe scripts\lab2_query.py'
& $PY scripts\lab2_query.py 2>$null | Tee-Object -FilePath logs\l2_query.txt
Done 'l2d_query'
