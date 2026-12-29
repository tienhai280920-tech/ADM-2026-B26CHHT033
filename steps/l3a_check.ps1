. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab3') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab3 - Buoc 1: kiem tra Bronze tu Lab 2'
Show 'Test-Path .\lake\bronze'
Test-Path .\lake\bronze
Show 'Get-Content .\reports\lab2_batch.json'
Get-Content .\reports\lab2_batch.json -Encoding UTF8
Done 'l3a_check'
