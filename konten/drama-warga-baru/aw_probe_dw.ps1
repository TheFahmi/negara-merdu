$env:DW_MODE = 'probe'
$env:DW_OUT = 'frames_probe_dw'
$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
Start-Process -FilePath $py -ArgumentList "C:\Users\alienware\ep8cap\dw_capture_aw.py" -WorkingDirectory "C:\Users\alienware\ep8cap" -WindowStyle Hidden
Write-Output "probe dw dimulai"
