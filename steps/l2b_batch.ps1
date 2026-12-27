. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Buoc 2: batch ingestion CSV -> Bronze Parquet'
Show '.\.venv\Scripts\python.exe scripts\lab2_batch.py'
& $PY scripts\lab2_batch.py | Out-File logs\l2_batch.txt -Encoding utf8
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-Content .\reports\lab2_batch.json | ConvertFrom-Json | Select-Object source_rows, bronze_rows, scale_demo_rows, bronze_partitions, notice | Format-List'
Get-Content .\reports\lab2_batch.json -Raw | ConvertFrom-Json | Select-Object source_rows, bronze_rows, scale_demo_rows, bronze_partitions, notice | Format-List
Copy-Item reports\lab2_batch.json reports\lab2\ -Force
Done 'l2b_batch'
