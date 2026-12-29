. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - Buoc 2: chen loi va tao Silver'
Show '.\.venv\Scripts\python.exe scripts\lab3_clean.py'
& $PY scripts\lab3_clean.py 2>$null | Tee-Object -FilePath logs\l3_clean.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-Content .\reports\lab3_quality.json'
Get-Content .\reports\lab3_quality.json -Encoding UTF8
Copy-Item reports\lab3_quality.json reports\lab3\ -Force
Done 'l3c_clean'
