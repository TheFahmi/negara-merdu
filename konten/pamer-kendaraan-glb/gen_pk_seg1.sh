#!/bin/bash
# Ulangi VO seg1 saja (gagal pertama: job >600s ditinggal backend saat X99 padat).
set -a; . /root/builds/voicestudio/container.env; set +a
cd /root/pk/vo
echo "=== seg1 ulang mulai $(date +%H:%M:%S) ==="
curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
  -F text="Selamat datang di Negara Merdu. Mulai hari ini, semua kendaraan di negara ini resmi tiga dimensi beneran — bukan lagi kotak berjalan." \
  -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
  -o "seg1.resp" http://127.0.0.1:3900/generate
head -c 4 "seg1.resp" | grep -q RIFF && mv "seg1.resp" "seg1.wav" || echo "seg1 BUKAN WAV: $(head -c 200 seg1.resp)"
echo "=== seg1 ulang selesai $(date +%H:%M:%S) ==="
ffprobe -v error -show_entries format=duration -of csv=p=0 seg1.wav 2>/dev/null || true
