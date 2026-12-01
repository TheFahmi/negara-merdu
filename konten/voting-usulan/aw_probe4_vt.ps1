$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd /c C:\Users\alienware\vtcap\probe3_vt.bat"; CurrentDirectory = "C:\Users\alienware\vtcap" }
Write-Output "WMI probe3 ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
