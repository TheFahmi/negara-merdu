$chrome = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*cap-profile*' })
$py = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*capture_aw*' })
Write-Output "chrome_capture_aktif: $($chrome.Count)"
Write-Output "python_capture_aktif: $($py.Count)"
$gpu = & nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv,noheader
Write-Output "gpu: $gpu"
