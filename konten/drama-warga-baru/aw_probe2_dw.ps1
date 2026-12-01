$env:DW_MODE = 'probe'
$env:DW_OUT = 'frames_probe_dw'
$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
$p = Start-Process -FilePath $py -ArgumentList "C:\Users\alienware\ep8cap\dw_capture_aw.py" -WorkingDirectory "C:\Users\alienware\ep8cap" -WindowStyle Hidden -RedirectStandardOutput "C:\Users\alienware\ep8cap\probe_out.txt" -RedirectStandardError "C:\Users\alienware\ep8cap\probe_err.txt" -PassThru
Write-Output "probe dw dimulai PID $($p.Id)"
