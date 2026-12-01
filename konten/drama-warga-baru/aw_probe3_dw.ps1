$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$script = "C:\Users\alienware\ep8cap\dw_capture_aw.py"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "`"$py`" $script probe"; CurrentDirectory = "C:\Users\alienware\ep8cap" }
Write-Output "probe WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
