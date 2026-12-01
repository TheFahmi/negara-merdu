Get-CimInstance Win32_Process -Filter "Name='chrome.exe'" | Where-Object { $_.CommandLine -like '*dwcap-profile*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
Start-Sleep -Seconds 2
New-Item -ItemType Directory -Force -Path "C:\Users\alienware\dwcap" | Out-Null
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$cmd = "`"$chrome`" --headless=new --remote-debugging-port=9333 --remote-debugging-address=127.0.0.1 --user-data-dir=C:\Users\alienware\dwcap-profile --window-size=720,1280 --use-angle=d3d11 --hide-scrollbars --mute-audio --no-first-run --disable-extensions about:blank"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd }
Write-Output "WMI create ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
Start-Sleep -Seconds 6
try { (Invoke-WebRequest -UseBasicParsing http://127.0.0.1:9333/json/version -TimeoutSec 6).StatusCode } catch { "CDP_FAIL" }
