$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$script = "C:\Users\alienware\ep7cap\ep7_capture_aw.py"
$cmd = "cmd /c set PROBE=1 && set EP7_SEGS=m1 && set EP7_OUT=frames_probe3 && set EP7_META=meta_probe3.json && set EP7_POSLOG=poslog_probe3.json && `"$py`" $script"
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "C:\Users\alienware\ep7cap" }
Write-Output "driver WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
