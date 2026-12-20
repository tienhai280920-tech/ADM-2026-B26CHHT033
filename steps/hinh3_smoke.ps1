. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Hinh 3 - Smoke test'
Show '.\.venv\Scripts\python.exe scripts\lab1_smoke.py'
& $PY scripts\lab1_smoke.py | Out-Null
Show 'Get-Content .\reports\lab1_environment.json'
Get-Content .\reports\lab1_environment.json
Copy-Item reports\lab1_environment.json reports\lab1\lab1_environment.json -Force
Done 'hinh3_smoke'
