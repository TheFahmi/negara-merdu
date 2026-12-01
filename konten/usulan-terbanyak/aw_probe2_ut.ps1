$env:PROBE = '1'
$env:UT_SEGS = 's0,s1,s2,m1,m2,m3,s4,s5'
$env:UT_OUT = 'frames_probe'
$env:UT_META = 'meta_probe.json'
$env:UT_POSLOG = 'poslog_probe.json'
$py = "C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe"
Start-Process -FilePath $py -ArgumentList "C:\Users\alienware\utcap\ut_capture_aw.py" -WorkingDirectory "C:\Users\alienware\utcap" -WindowStyle Hidden -RedirectStandardOutput "C:\Users\alienware\utcap\probe_out.txt" -RedirectStandardError "C:\Users\alienware\utcap\probe_err.txt"
Write-Output "probe UT (dengan redirect) dimulai"
