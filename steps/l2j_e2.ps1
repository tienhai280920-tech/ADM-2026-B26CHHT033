. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - E2 quy mo 1x 5x 10x'
Show '.\.venv\Scripts\python.exe scripts\lab2_e2_scale.py'
& $PY scripts\lab2_e2_scale.py 2>$null | Tee-Object -FilePath logs\l2_e2.txt
Copy-Item reports\lab2_e2_scale.json reports\lab2\ -Force
Done 'l2j_e2'
