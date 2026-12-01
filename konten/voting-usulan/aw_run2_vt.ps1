$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd /c C:\Users\alienware\vtcap\run_vt.bat"; CurrentDirectory = "C:\Users\alienware\vtcap" }
Write-Output "WMI run ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
