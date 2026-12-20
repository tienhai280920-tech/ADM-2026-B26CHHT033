. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Thay doi 5 -> 10 nhom'
$src = Get-Content scripts\lab1_smoke.py -Raw
$mod = $src.Replace("% 5))", "% 10))").Replace("len(result['groups']) == 5", "len(result['groups']) == 10").Replace("c == 2000", "c == 1000")
[IO.File]::WriteAllText((Join-Path $ROOT 'scripts\lab1_smoke.py'), $mod)
Show "Select-String scripts\lab1_smoke.py -Pattern '% 10|== 10|== 1000'   # sau khi sua"
Select-String scripts\lab1_smoke.py -Pattern '% 10|== 10|== 1000' | ForEach-Object { "  dong $($_.LineNumber): $($_.Line.Trim())" }
Show '.\.venv\Scripts\python.exe scripts\lab1_smoke.py'
& $PY scripts\lab1_smoke.py | Out-Null
Write-Host ("Exit code: " + $LASTEXITCODE)
Show 'Get-Content .\reports\lab1_environment.json | ConvertFrom-Json | ConvertTo-Json -Compress'
$j = Get-Content .\reports\lab1_environment.json -Raw
[IO.File]::WriteAllText((Join-Path $ROOT 'reports\lab1\lab1_environment_10groups.json'), $j)
$j | ConvertFrom-Json | ConvertTo-Json -Compress
[IO.File]::WriteAllText((Join-Path $ROOT 'scripts\lab1_smoke.py'), $src)
Show '# Khoi phuc ma goc (% 5) va chay lai'
& $PY scripts\lab1_smoke.py | Out-Null
Get-Content .\reports\lab1_environment.json | ConvertFrom-Json | ConvertTo-Json -Compress
Done 'b_10nhom'
