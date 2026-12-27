. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Truy van tu chinh sua (hr, weathersit)'
Show '.\.venv\Scripts\python.exe scripts\lab2_query_custom.py'
& $PY scripts\lab2_query_custom.py 2>$null | Tee-Object -FilePath logs\l2_custom.txt
Copy-Item reports\lab2_query_custom.json reports\lab2\ -Force
Done 'l2e_custom'
