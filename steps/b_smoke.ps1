. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Hinh 3 - Smoke test (lab1_smoke.py)'
Show '.\.venv\Scripts\python.exe scripts\lab1_smoke.py'
& $PY scripts\lab1_smoke.py | Out-Null
Write-Host ("Exit code: " + $LASTEXITCODE + "  (0 = cac assert 5 nhom x 2000 deu dat)")
Show 'Get-Content .\reports\lab1_environment.json | ConvertFrom-Json | ConvertTo-Json -Compress'
Get-Content .\reports\lab1_environment.json | ConvertFrom-Json | ConvertTo-Json -Compress
Done 'b_smoke'
