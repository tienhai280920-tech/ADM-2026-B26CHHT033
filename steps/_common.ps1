$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
$ROOT = Split-Path -Parent $PSScriptRoot
Set-Location $ROOT
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
$jh = [Environment]::GetEnvironmentVariable('JAVA_HOME','Machine')
if (-not $jh) { $d = Get-ChildItem 'C:\Program Files\Eclipse Adoptium' -Directory -Filter 'jdk-17*' -ErrorAction SilentlyContinue | Select-Object -First 1; if ($d) { $jh = $d.FullName } }
if ($jh) { $env:JAVA_HOME = $jh; $env:Path = "$jh\bin;" + $env:Path }
$env:PYTHONUTF8 = '1'; $env:PYTHONIOENCODING = 'utf-8'
$PY = Join-Path $ROOT '.venv\Scripts\python.exe'
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab1') | Out-Null
function Show($cmd) { Write-Host ("PS " + (Get-Location).Path + "> " + $cmd) -ForegroundColor Yellow }
function Done($name) { New-Item -ItemType File -Force -Path (Join-Path $ROOT "logs\$name.done") | Out-Null }
try { $host.UI.RawUI.BufferSize = New-Object Management.Automation.Host.Size(150, 3000); $host.UI.RawUI.WindowSize = New-Object Management.Automation.Host.Size(150, 50) } catch {}
Clear-Host
New-Item -ItemType Directory -Force (Join-Path $ROOT 'reports\lab2') | Out-Null
function Run($cmd) { Show $cmd; Invoke-Expression $cmd }
