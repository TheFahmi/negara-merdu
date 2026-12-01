@echo off
cd /d C:\Users\alienware\dwcap
set UT_SEGS=s1
set UT_OUT=frames_test
set UT_META=meta_test.json
set UT_POSLOG=poslog_test.json
"C:\Users\alienware\AppData\Local\Programs\Python\Python312\python.exe" C:\Users\alienware\dwcap\dw_capture_aw.py >> C:\Users\alienware\dwcap\test_out.txt 2>&1
