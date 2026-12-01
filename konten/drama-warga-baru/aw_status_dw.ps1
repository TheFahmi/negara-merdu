$out = @()
$out += "=== python processes ==="
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object { $out += "$($_.ProcessId) $($_.CommandLine)" }
$out += "=== ep8cap dirs ==="
Get-ChildItem "C:\Users\alienware\ep8cap" -Directory | ForEach-Object { $out += $_.Name }
$out += "=== frames_probe_dw count ==="
$out += (Get-ChildItem "C:\Users\alienware\ep8cap\frames_probe_dw" -ErrorAction SilentlyContinue | Measure-Object).Count
$out += "=== frames_dw count ==="
$out += (Get-ChildItem "C:\Users\alienware\ep8cap\frames_dw" -ErrorAction SilentlyContinue | Measure-Object).Count
$out += "=== capture.log lines ==="
$out += (Get-Content "C:\Users\alienware\ep8cap\capture.log" | Measure-Object -Line).Lines
$out += "=== capture.log tail 15 ==="
$out += Get-Content "C:\Users\alienware\ep8cap\capture.log" -Tail 15
$out += "=== probe_err.txt ==="
$out += Get-Content "C:\Users\alienware\ep8cap\probe_err.txt" -ErrorAction SilentlyContinue
$out += "=== probe_out.txt ==="
$out += Get-Content "C:\Users\alienware\ep8cap\probe_out.txt" -ErrorAction SilentlyContinue
$out | Set-Content "C:\Users\alienware\ep8cap\status_dw.txt"
Write-Output "status ditulis"
