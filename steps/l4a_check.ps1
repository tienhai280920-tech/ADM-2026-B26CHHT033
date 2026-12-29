. "$PSScriptRoot\_common.ps1"
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab4') | Out-Null
$host.UI.RawUI.WindowTitle = 'Lab4 - Buoc 1: kiem tra Silver'
Show 'Get-Content .\reports\lab3_validation.json'
Get-Content .\reports\lab3_validation.json -Encoding UTF8
Show 'Test-Path .\lake\silver'
Test-Path .\lake\silver
Done 'l4a_check'
