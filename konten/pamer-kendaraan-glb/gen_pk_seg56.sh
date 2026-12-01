#!/bin/bash
# Rekam ulang VO seg5 & seg6 Pamer Kendaraan GLB (teks baru, tanpa kendaraan yang tidak tampil).
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/pk/vo
cd /root/pk/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
  ffprobe -v error -show_entries format=duration -of csv=p=0 "seg${n}.wav" 2>/dev/null || true
}
gen 5 "Untuk urusan angkut-mengangkut, ada truk terpal — truk logistik negara yang siap membawa muatan ke seluruh penjuru kota."
gen 6 "Sampai yang paling kecil pun dibuatkan modelnya: motor warga. Kecil-kecil begini, tetap tiga dimensi penuh."
echo "VO PK SEG56 SELESAI"
ls -la seg5.wav seg6.wav
