$n = 0
Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*utcap-profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force; $n++ }
Write-Output "chrome capture UT ditutup: $n proses"
