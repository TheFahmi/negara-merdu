#!/bin/bash
# Gen VO Episode 7 Negara Merdu (formula baru). Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/ep7/vo
cd /root/ep7/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
}
gen 1 "Komentar RUMAH di postingan ini — rumahmu langsung dibangun di Negara Merdu. Gratis, tanpa download."
gen 2 "Absen warga baru! Nomor empat puluh tujuh, @jr.natharaa, Blok 1881 Kavling 22. Nomor empat puluh delapan, @sintira_sintira, Blok 1881 Kavling 23. Rumah kalian sudah berdiri. Selamat datang di negara ini!"
gen 3 "Negara ini sekarang empat puluh delapan warga. Kas Negara tujuh juta tiga ratus empat puluh ribu rupiah, dari like dan share kalian. Bus, KRL, dan semua kendaraan sudah tiga dimensi semua."
gen 4 "Giliranmu kapan? Komentar RUMAH sekarang. Yang follow bukan penonton — tapi warga."
echo "VO EP7 SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
