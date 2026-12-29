. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Thu muc models/'
Show 'Get-ChildItem .\models -Recurse -Depth 2 | Select-Object FullName'
Get-ChildItem .\models -Recurse -Depth 2 | Where-Object { $_.Name -notlike '.*.crc' } | ForEach-Object { [pscustomobject]@{ Path = $_.FullName.Replace($ROOT + '\',''); Bytes = $(if ($_.PSIsContainer) {'<DIR>'} else {$_.Length}) } } | Format-Table -AutoSize
foreach ($m in 'linear_regression','random_forest') { "{0}: {1:N1} KB" -f $m, ((Get-ChildItem .\models\$m -Recurse -File | Measure-Object Length -Sum).Sum/1KB) }
Done 'l4e_models_dir'
