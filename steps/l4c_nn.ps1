. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Buoc 3: MLP 2 tang an tren CPU'
Show '.\.venv\Scripts\python.exe scripts\lab4_nn.py'
& $PY scripts\lab4_nn.py 2>$null | Tee-Object -FilePath logs\l4_nn.txt
Write-Host ("Exit code: " + $LASTEXITCODE)
Copy-Item reports\lab4_nn.json reports\lab4\ -Force
Done 'l4c_nn'
