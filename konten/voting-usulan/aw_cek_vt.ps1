Get-ChildItem "C:\Users\alienware\vtcap" | Select-Object Name,Length | Format-Table -AutoSize | Out-String
$py = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -like '*capture_aw*' })
$ch = @(Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*vtcap-profile*' })
Write-Output "python_capture: $($py.Count)  chrome_vtcap: $($ch.Count)"
if (Test-Path "C:\Users\alienware\vtcap\capture.log") { Get-Content "C:\Users\alienware\vtcap\capture.log" -Tail 12 }
if (Test-Path "C:\Users\alienware\vtcap\probe_out.txt") { Get-Content "C:\Users\alienware\vtcap\probe_out.txt" -Tail 5 }
