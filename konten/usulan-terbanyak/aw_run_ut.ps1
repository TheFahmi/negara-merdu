$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$script = "C:\Users\alienware\utcap\ut_capture_aw.py"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "`"$py`" $script"; CurrentDirectory = "C:\Users\alienware\utcap" }
Write-Output "driver WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
