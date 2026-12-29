. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - Buoc 5: kiem chung dac trung moi'
Show '.\.venv\Scripts\python.exe scripts\lab3_features.py'
& $PY scripts\lab3_features.py 2>$null | Out-File logs\l3_features.txt -Encoding utf8
Write-Host ("Exit code: " + $LASTEXITCODE)
$j = Get-Content .\reports\lab3_features.json -Raw -Encoding UTF8 | ConvertFrom-Json
Show '$j.examples | Format-Table'
$j.examples | Format-Table instant, dteday, weekday, hr, is_weekend, is_peak, hr_sin, hr_cos, cnt -AutoSize
Show '$j.cyclic_distance'
$j.cyclic_distance | Format-List
"avg_cnt_by_is_peak    : " + ($j.avg_cnt_by_is_peak | ConvertTo-Json -Compress)
"avg_cnt_by_is_weekend : " + ($j.avg_cnt_by_is_weekend | ConvertTo-Json -Compress)
Copy-Item reports\lab3_features.json reports\lab3\ -Force
Done 'l3f_features'
