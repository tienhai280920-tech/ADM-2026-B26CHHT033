. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - scale_demo 10x -> 15x'
Show '.\.venv\Scripts\python.exe scripts\lab2_scale15.py'
& $PY scripts\lab2_scale15.py 2>$null | Tee-Object -FilePath logs\l2_scale15.txt
Copy-Item reports\lab2_scale15.json reports\lab2\ -Force
Done 'l2h_scale15'
