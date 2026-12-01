$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$cmd = "cmd /c `"`"$py`" C:\Users\alienware\utcap\ut_capture_aw.py >> C:\Users\alienware\utcap\run_out.txt 2>&1`""
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "C:\Users\alienware\utcap" }
Write-Output "run WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
