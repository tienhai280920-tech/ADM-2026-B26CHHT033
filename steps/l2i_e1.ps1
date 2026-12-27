. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - E1 micro-batch 4x30 vs 6x20'
Show '.\.venv\Scripts\python.exe scripts\lab2_e1_microbatch.py'
& $PY scripts\lab2_e1_microbatch.py 2>$null | Tee-Object -FilePath logs\l2_e1.txt
Copy-Item reports\lab2_e1_microbatch.json reports\lab2\ -Force
Done 'l2i_e1'
