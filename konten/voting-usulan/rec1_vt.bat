@echo off
cd /d C:\Users\alienware\vtcap
set UT_SEGS=s1b
set UT_OUT=frames_b
set UT_META=meta_b.json
set UT_POSLOG=poslog_b.json
"C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe" C:\Users\alienware\vtcap\vt_capture_aw.py >> C:\Users\alienware\vtcap\rec1_out.txt 2>&1
