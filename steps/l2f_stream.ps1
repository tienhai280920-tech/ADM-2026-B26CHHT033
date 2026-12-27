. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Buoc 4: Structured Streaming 4 x 30'
Show '.\.venv\Scripts\python.exe scripts\lab2_stream.py'
& $PY scripts\lab2_stream.py 2>$null | Tee-Object -FilePath logs\l2_stream.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-ChildItem .\stream\inbox'
Get-ChildItem .\stream\inbox | ForEach-Object { "{0}  {1} bytes  {2} events" -f $_.Name, $_.Length, (Get-Content $_.FullName).Count }
Show 'Get-ChildItem .\stream\checkpoint -Recurse -Directory ; Get-ChildItem .\stream\checkpoint\commits'
(Get-ChildItem .\stream\checkpoint -Recurse -Directory | ForEach-Object { $_.FullName.Replace("$ROOT\", '') }) -join '   '
'commits: ' + ((Get-ChildItem .\stream\checkpoint\commits -File | Where-Object { $_.Name -notlike '.*' } | Select-Object -ExpandProperty Name) -join ', ')
Copy-Item reports\lab2_stream.json reports\lab2\ -Force
Done 'l2f_stream'
