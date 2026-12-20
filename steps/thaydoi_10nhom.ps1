. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Thay doi 5 -> 10 nhom'
$src = Get-Content scripts\lab1_smoke.py -Raw
$mod = $src.Replace("% 5))", "% 10))").Replace("len(result['groups']) == 5", "len(result['groups']) == 10").Replace("c == 2000", "c == 1000")
[IO.File]::WriteAllText((Join-Path $ROOT 'scripts\lab1_smoke.py'), $mod)
Show '# Da sua lab1_smoke.py: % 5 -> % 10, kiem tra 10 nhom x 1000'
Show '.\.venv\Scripts\python.exe scripts\lab1_smoke.py'
& $PY scripts\lab1_smoke.py | Out-Null
Get-Content reports\lab1_environment.json | Tee-Object -FilePath reports\lab1\lab1_environment_10groups.json
[IO.File]::WriteAllText((Join-Path $ROOT 'scripts\lab1_smoke.py'), $src)
Show '# Da khoi phuc ma goc, chay lai de xac nhan'
& $PY scripts\lab1_smoke.py | Out-Null
Get-Content reports\lab1_environment.json
Done 'thaydoi_10nhom'
