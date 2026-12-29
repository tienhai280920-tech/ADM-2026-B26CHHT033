. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - E1: so sanh chinh sach hum thieu'
Show '.\.venv\Scripts\python.exe scripts\lab3_e1_missing.py'
& $PY scripts\lab3_e1_missing.py 2>$null | Tee-Object -FilePath logs\l3_e1.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Copy-Item reports\lab3_e1_missing.json reports\lab3\ -Force
Done 'l3g_e1'
