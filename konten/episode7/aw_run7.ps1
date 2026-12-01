param([string]$Mode = "PROBE")
$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$script = "C:\Users\alienware\ep7cap\ep7_capture_aw.py"
if ($Mode -eq "PROBE") { $cmd = "cmd /c set PROBE=1 && set EP7_OUT=frames_probe && set EP7_META=meta_probe.json && set EP7_POSLOG=poslog_probe.json && `"$py`" $script" }
elseif ($Mode -eq "PROBE2") { $cmd = "cmd /c set PROBE=1 && set EP7_SEGS=s1,m1 && set EP7_OUT=frames_probe2 && set EP7_META=meta_probe2.json && set EP7_POSLOG=poslog_probe2.json && `"$py`" $script" }
else { $cmd = "`"$py`" $script" }
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = "C:\Users\alienware\ep7cap" }
Write-Output "driver WMI ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
