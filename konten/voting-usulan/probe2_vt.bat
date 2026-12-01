@echo off
cd /d C:\Users\alienware\vtcap
set PROBE=1
set UT_SEGS=e1,e2
set UT_OUT=frames_probe2
set UT_META=meta_probe2.json
set UT_POSLOG=poslog_probe2.json
"C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe" C:\Users\alienware\vtcap\vt_capture_aw.py >> C:\Users\alienware\vtcap\probe2_out.txt 2>&1
