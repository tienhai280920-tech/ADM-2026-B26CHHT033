. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Lab3 - Cay thu muc lake/silver'
Show 'Get-ChildItem .\lake\silver -Recurse | Select-Object FullName, Length'
Get-ChildItem .\lake\silver -Recurse | ForEach-Object { [pscustomobject]@{ Path = $_.FullName.Replace($ROOT + '\',''); Bytes = $(if ($_.PSIsContainer) {'<DIR>'} else {$_.Length}) } } | Format-Table -AutoSize
$files = Get-ChildItem .\lake\silver -Recurse -Filter *.parquet
"parquet files = $($files.Count) ; size = {0:N3} MB" -f (($files | Measure-Object Length -Sum).Sum/1MB)
Done 'l3e_tree'
