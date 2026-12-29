. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Buoc 2: Spark ML (LR, RF, baseline)'
Show '.\.venv\Scripts\python.exe scripts\lab4_models.py'
$t = Measure-Command { & $PY scripts\lab4_models.py 2>$null | Out-File logs\l4_models.txt -Encoding utf8 }
Write-Host ("Exit code: " + $LASTEXITCODE + " ; thoi gian: {0:N1} s" -f $t.TotalSeconds)
Show 'Get-Content .\reports\lab4_models.json | ConvertFrom-Json'
$j = Get-Content .\reports\lab4_models.json -Raw -Encoding UTF8 | ConvertFrom-Json
"n_train = $($j.n_train) ; n_test = $($j.n_test) ; epoch_split_cutoff = $($j.epoch_split_cutoff) (" + [DateTimeOffset]::FromUnixTimeSeconds([int64]$j.epoch_split_cutoff).UtcDateTime.ToString('yyyy-MM-dd HH:mm') + " UTC)"
"feature_columns (" + $j.feature_columns.Count + "): " + ($j.feature_columns -join ', ')
"excluded_leakage_columns: " + ($j.excluded_leakage_columns -join ', ')
$rows = @([pscustomobject]@{ model='baseline_train_mean'; rmse=[math]::Round($j.baseline_train_mean.rmse,3); mae=[math]::Round($j.baseline_train_mean.mae,3); r2='-' })
foreach ($m in 'linear_regression','random_forest') { $rows += [pscustomobject]@{ model=$m; rmse=[math]::Round($j.models.$m.rmse,3); mae=[math]::Round($j.models.$m.mae,3); r2=[math]::Round($j.models.$m.r2,4) } }
$rows | Format-Table -AutoSize
Copy-Item reports\lab4_models.json reports\lab4\ -Force
Done 'l4b_models'
