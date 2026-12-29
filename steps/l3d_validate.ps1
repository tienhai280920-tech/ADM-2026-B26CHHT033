. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - Buoc 3: validation tu dong'
Show '.\.venv\Scripts\python.exe scripts\lab3_validate.py'
& $PY scripts\lab3_validate.py 2>$null | Out-File logs\l3_validate.txt -Encoding utf8
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-Content .\reports\lab3_validation.json'
Get-Content .\reports\lab3_validation.json -Encoding UTF8
Copy-Item reports\lab3_validation.json reports\lab3\ -Force
Done 'l3d_validate'
