. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - E2: kiem thu quy tac (expected vs actual)'
Show '.\.venv\Scripts\python.exe scripts\lab3_e2_tests.py'
& $PY scripts\lab3_e2_tests.py 2>$null | Tee-Object -FilePath logs\l3_e2.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Copy-Item reports\lab3_e2_tests.json reports\lab3\ -Force
Done 'l3h_e2'
