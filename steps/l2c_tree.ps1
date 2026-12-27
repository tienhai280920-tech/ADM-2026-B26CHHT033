. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab2 - Cay thu muc lake/bronze (yr/mnth)'
Show 'Get-ChildItem .\lake\bronze -Directory | Select-Object Name'
Get-ChildItem .\lake\bronze -Directory | Select-Object Name | Format-Table -HideTableHeaders
Show 'Get-ChildItem .\lake\bronze\yr=0 -Directory | Select-Object -ExpandProperty Name'
(Get-ChildItem .\lake\bronze\yr=0 -Directory | Select-Object -ExpandProperty Name) -join '  '
Show 'Get-ChildItem .\lake\bronze\yr=0\mnth=1'
Get-ChildItem .\lake\bronze\yr=0\mnth=1 | Format-Table Name, Length -AutoSize
Show '(so thu muc mnth, so file parquet, dung luong Bronze)'
$parts = (Get-ChildItem .\lake\bronze -Directory -Recurse | Where-Object { $_.Name -like 'mnth=*' }).Count
$files = Get-ChildItem .\lake\bronze -Recurse -Filter *.parquet
"partitions yr/mnth = $parts ; parquet files = $($files.Count) ; size = {0:N3} MB" -f (($files | Measure-Object Length -Sum).Sum/1MB)
Done 'l2c_tree'
