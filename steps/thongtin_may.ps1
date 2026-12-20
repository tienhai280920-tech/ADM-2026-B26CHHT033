. "$PSScriptRoot\_common.ps1"
$host.UI.RawUI.WindowTitle = 'Thong tin may'
$os = Get-CimInstance Win32_OperatingSystem; $cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$ram = [math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB, 1)
$out = @("OS=$($os.Caption) $($os.Version) $($os.OSArchitecture)", "CPU=$($cpu.Name.Trim())", "Cores=$($cpu.NumberOfCores) Threads=$($cpu.NumberOfLogicalProcessors)", "RAM_GB=$ram", "JAVA_HOME=$env:JAVA_HOME")
$out | Tee-Object -FilePath logs\sysinfo.txt
Show 'Get-ChildItem (thu muc du an)'
Get-ChildItem $ROOT | Format-Table Mode, LastWriteTime, Name -AutoSize
Done 'thongtin_may'
