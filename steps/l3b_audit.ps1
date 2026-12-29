. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - Audit chat luong TRUOC lam sach'
Show '.\.venv\Scripts\python.exe scripts\lab3_audit.py'
& $PY scripts\lab3_audit.py 2>$null | Out-File logs\l3_audit.txt -Encoding utf8
Write-Host ("Exit code: " + $LASTEXITCODE)
$j = Get-Content .\reports\lab3_audit.json -Raw -Encoding UTF8 | ConvertFrom-Json
Show '(bang audit: Bronze goc vs ban loi trong RAM)'
$rows = foreach ($k in 'rows','duplicate_instant','null_hum','bad_temp','bad_cnt','inconsistent_cnt','null_event_ts','bad_hr','bad_mnth','bad_weekday','bad_workingday','bad_hum_range') {
  [pscustomobject]@{ check = $k; bronze = $j.bronze_audit.$k; dirty = $j.dirty_audit.$k } }
$rows | Format-Table -AutoSize
"sum_of_group_counts (dup+null_hum+bad_temp+bad_cnt) = $($j.sum_of_group_counts)"
"distinct_instant_with_any_error_or_dup             = $($j.distinct_instant_with_any_error_or_dup)"
"overlap: " + ($j.overlap_examples | ConvertTo-Json -Compress)
Copy-Item reports\lab3_audit.json reports\lab3\ -Force
Done 'l3b_audit'
