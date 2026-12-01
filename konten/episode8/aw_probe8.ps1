$env:PROBE = '1'
$env:EP8_SEGS = 's1,a1'
$env:EP8_OUT = 'frames_probe'
$env:EP8_META = 'meta_probe.json'
$env:EP8_POSLOG = 'poslog_probe.json'
$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
Start-Process -FilePath $py -ArgumentList "C:\Users\alienware\ep8cap\ep8_capture_aw.py" -WorkingDirectory "C:\Users\alienware\ep8cap" -WindowStyle Hidden
Write-Output "probe ep8 dimulai"
