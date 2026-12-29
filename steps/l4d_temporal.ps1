. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Buoc 4: bien dong theo nam/thang'
Show '.\.venv\Scripts\python.exe scripts\lab4_temporal.py'
& $PY scripts\lab4_temporal.py 2>$null | Out-File logs\l4_temporal.txt -Encoding utf8
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-Content .\reports\lab4_temporal.json | ConvertFrom-Json'
$j = Get-Content .\reports\lab4_temporal.json -Raw -Encoding UTF8 | ConvertFrom-Json
$j.by_year | Format-Table yr, mean_cnt, n -AutoSize
($j.by_month | ForEach-Object { "thang " + $_.mnth + ": " + $_.mean_cnt }) -join ' | '
"caution: " + $j.caution
Copy-Item reports\lab4_temporal.json reports\lab4\ -Force
Done 'l4d_temporal'
