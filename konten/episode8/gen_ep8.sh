#!/bin/bash
# Gen VO Episode 8 Negara Merdu (formula baru). Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
# Hanya seg2 & seg3 yang direkam baru; seg1 & seg4 memakai ulang berkas Episode 7.
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/ep8/vo
cd /root/ep8/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
}
gen 2 "Absen warga baru! Nomor empat puluh sembilan, @prat.of.adn4n, Blok 1881 Kavling 24. Rumahmu sudah berdiri. Selamat datang di negara ini!"
gen 3 "Negara ini sekarang empat puluh sembilan warga — satu lagi menuju lima puluh. Kas Negara tujuh juta tiga ratus empat puluh ribu rupiah, dari like dan share kalian. Bus, KRL, dan semua kendaraan sudah tiga dimensi semua."
echo "VO EP8 SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
