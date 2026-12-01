@echo off
cd /d C:\Users\alienware\vtcap
set PROBE=1
set UT_SEGS=e3
set UT_OUT=frames_probe3
set UT_META=meta_probe3.json
set UT_POSLOG=poslog_probe3.json
"C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe" C:\Users\alienware\vtcap\vt_capture_aw.py >> C:\Users\alienware\vtcap\probe3_out.txt 2>&1
