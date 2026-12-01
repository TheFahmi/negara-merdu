$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd /c C:\Users\alienware\vtcap\rec1_vt.bat"; CurrentDirectory = "C:\Users\alienware\vtcap" }
Write-Output "WMI rec1 ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
