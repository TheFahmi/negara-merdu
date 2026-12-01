param([string]$Bat)
$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = "cmd /c $Bat"; CurrentDirectory = "C:\Users\alienware\vtcap" }
Write-Output "WMI bat ReturnValue: $($r.ReturnValue) ProcessId: $($r.ProcessId)"
