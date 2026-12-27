. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Buoc 1: du lieu va schema CSV'
Show '.\.venv\Scripts\python.exe scripts\generate_data.py'
& $PY scripts\generate_data.py
Show 'Get-Content .\data\raw\hour.csv -TotalCount 4'
Get-Content .\data\raw\hour.csv -TotalCount 4
Show '.\.venv\Scripts\python.exe scripts\lab2_schema.py'
& $PY scripts\lab2_schema.py 2>$null | Tee-Object -FilePath logs\l2_schema.txt
Done 'l2a_schema'
