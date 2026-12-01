@echo off
cd /d C:\Users\alienware\vtcap
set PROBE=1
set UT_SEGS=s1,s2,s3,s4,s5
set UT_OUT=frames_probe
set UT_META=meta_probe.json
set UT_POSLOG=poslog_probe.json
"C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe" C:\Users\alienware\vtcap\vt_capture_aw.py >> C:\Users\alienware\vtcap\probe_out.txt 2>&1
