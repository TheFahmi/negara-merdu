#!/bin/bash
# Gen VO video Dua Warung Negara Merdu. Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/dw/vo
cd /root/dw/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
}
gen 1 "Dua usulan warga sudah berdiri — satu blok, dua warung! Ini hasil voting kalian."
gen 2 "Pertama, Warteg Bahari. Usulan yang memimpin voting: etalase lauk lengkap, buka untuk semua warga."
gen 3 "Di sebelahnya, Warung Madura — usulan pertama dari Agam, dan Agam sendiri yang jadi penjualnya. Buka dua puluh empat jam."
gen 4 "Ada yang usul sekolah juga. Sekolahnya sudah ada — Sekolah Terpadu Merdu, dari TK sampai SMA."
gen 5 "Voting berikutnya masih jalan: Kolam Galatama atau Rumah Sakit — like komentarnya di video usulan. Komentar RUMAH untuk rumahmu. Follow Negara Merdu, rumahmu langsung dibangun."
echo "VO DW SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
