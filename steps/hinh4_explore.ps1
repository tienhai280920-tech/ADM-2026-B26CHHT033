. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Hinh 4 - Khao sat Bike Sharing'
Show '.\.venv\Scripts\python.exe scripts\lab1_explore.py'
& $PY scripts\lab1_explore.py | Tee-Object -FilePath logs\explore.txt
Done 'hinh4_explore'
