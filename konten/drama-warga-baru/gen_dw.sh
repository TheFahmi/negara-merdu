#!/bin/bash
# Gen VO Drama "Warga Baru Keliling Negara" Negara Merdu. Profil e076e62d (Narator Pinarak)
# di X99, SATU take utuh per segmen, semua peran satu suara.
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
gen 1 "Warga baru kita, @prat.of.adn4n, hari ini pertama kali keliling negaranya. Kamu juga bisa tinggal di sini — komentar RUMAH, follow, rumahmu langsung dibangun."
gen 2 "Selamat datang di Negara Merdu. Rumahmu sudah berdiri. Sekarang, ayo keliling negaramu."
gen 3 "Naik Bus Trans Merdu dari halte dekat rumahnya — sembilan bus, tiga koridor, semua gratis untuk warga."
gen 4 "Turun di hub, lanjut KRL Merdu. Dari Stasiun Merdu ke Stasiun Merdu Utara, lewat jantung negara."
gen 5 "Sampai. Negara ini dibangun untuk warganya. Giliranmu kapan? Komentar RUMAH sekarang. Yang follow bukan penonton — tapi warga."
echo "VO DW SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
