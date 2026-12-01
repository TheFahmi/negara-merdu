#!/bin/bash
# Gen VO video Usulan Terbanyak Negara Merdu. Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/ut/vo
cd /root/ut/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
}
gen 1 "Komentar dengan like terbanyak malam ini, besok sudah berdiri di negara ini. Bangunan berikutnya Negara Merdu, kalian yang tentukan."
gen 2 "Ini buktinya. Toko Pancing ini usulan warga — dan pengusulnya, @drennvanzz_, sekarang jadi pemiliknya."
gen 3 "Caranya gampang. Tulis usulanmu di komentar: warung, bengkel, sekolah, rumah sakit, terserah. Like usulan yang kamu dukung. Yang paling banyak like, itu yang dibangun — pengusulnya jadi pemiliknya."
gen 4 "Dan warga kelima puluh dapat kavling terakhir di Blok 1881. Komentar RUMAH untuk rumahmu, tulis usulanmu untuk bangunan berikutnya."
gen 5 "Negara ini dibangun dari komentar kalian. Yang follow bukan penonton — tapi warga."
echo "VO UT SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
