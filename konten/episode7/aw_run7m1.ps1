$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$script = "C:\Users\alienware\ep7cap\ep7_capture_aw.py"
$cmd = "cmd /c set EP7_SEGS=m1 && set EP7_OUT=frames_m1b && set EP7_META=meta_m1b.json && set EP7_POSLOG=poslog_m1b.json && `"$py`" $script"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "C:\Users\alienware\ep7cap" }
Write-Output "driver WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
