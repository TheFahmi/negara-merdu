$n = 0
Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*vtcap-profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $n++ }
Write-Output "chrome capture VT ditutup: $n proses"
