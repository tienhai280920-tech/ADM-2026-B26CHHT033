. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Hinh 4a - printSchema va show(10)'
Show 'Get-Item .\data\raw\hour.csv | Select-Object Name, Length'
Get-Item .\data\raw\hour.csv | Select-Object Name, Length | Format-Table -AutoSize
Show '.\.venv\Scripts\python.exe scripts\lab1_explore.py   (phan dau: printSchema)'
$o = & $PY scripts\lab1_explore.py 2>$null; $o | Select-Object -First 19
Done 'b_explore'
