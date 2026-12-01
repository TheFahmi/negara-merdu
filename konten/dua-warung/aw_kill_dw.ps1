$n = 0
Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*dwcap-profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $n++ }
Write-Output "chrome capture DW ditutup: $n proses"
