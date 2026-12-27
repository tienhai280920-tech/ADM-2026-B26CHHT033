. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Thay doi maxFilesPerTrigger 1 -> 2'
Show '.\.venv\Scripts\python.exe scripts\lab2_stream_mfpt2.py'
& $PY scripts\lab2_stream_mfpt2.py 2>$null | Tee-Object -FilePath logs\l2_mfpt2.txt
Copy-Item reports\lab2_stream_mfpt2.json reports\lab2\ -Force
Done 'l2g_mfpt2'
