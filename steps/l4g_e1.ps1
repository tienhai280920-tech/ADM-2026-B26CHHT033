. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - E1: phan loai cnt > P75 train'
Show '.\.venv\Scripts\python.exe scripts\lab4_e1_classify.py'
& $PY scripts\lab4_e1_classify.py 2>$null | Tee-Object -FilePath logs\l4_e1.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Copy-Item reports\lab4_e1_classify.json reports\lab4\ -Force
Done 'l4g_e1'
