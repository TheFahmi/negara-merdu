$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd /c C:\Users\alienware\vtcap\probe_vt.bat"; CurrentDirectory = "C:\Users\alienware\vtcap" }
Write-Output "WMI probe ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
