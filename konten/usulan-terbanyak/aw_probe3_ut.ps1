$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$cmd = "cmd /c `"set PROBE=1&& set UT_SEGS=s0,s1,s2,m1,m2,m3,s4,s5&& set UT_OUT=frames_probe&& set UT_META=meta_probe.json&& set UT_POSLOG=poslog_probe.json&& `"$py`" C:\Users\alienware\utcap\ut_capture_aw.py >> C:\Users\alienware\utcap\probe_out.txt 2>&1`""
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "C:\Users\alienware\utcap" }
Write-Output "probe WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
