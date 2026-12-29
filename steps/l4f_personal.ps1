. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Dieu chinh bat buoc: numTrees va feature'
Show '.\.venv\Scripts\python.exe scripts\lab4_personal.py'
& $PY scripts\lab4_personal.py 2>$null | Tee-Object -FilePath logs\l4_personal.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Copy-Item reports\lab4_personal.json reports\lab4\ -Force
Done 'l4f_personal'
