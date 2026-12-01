#!/bin/bash
# Gen VO video Voting Usulan Negara Merdu. Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
set -a; . /root/builds/voicestudio/container.env; set +a
mkdir -p /root/vt/vo
cd /root/vt/vo
gen() {
  local n="$1" teks="$2"
  echo "=== seg${n} mulai $(date +%H:%M:%S) ==="
  curl -s -m 1200 -X POST -H "Authorization: Bearer $OMNIVOICE_API_KEY" \
    -F text="$teks" -F profile_id=e076e62d -F speed=1.0 -F language=Indonesian \
    -o "seg${n}.resp" http://127.0.0.1:3900/generate
  head -c 4 "seg${n}.resp" | grep -q RIFF && mv "seg${n}.resp" "seg${n}.wav" || echo "seg${n} BUKAN WAV: $(head -c 200 seg${n}.resp)"
  echo "=== seg${n} selesai $(date +%H:%M:%S) ==="
}
gen 1 "Tiga usulan masuk, like-nya seri. Satu yang dibangun — kalian yang memutuskan. Voting dibuka!"
gen 2 "Kandidat pertama: Warung Madura. Usulan Agam — kalau menang, dia yang jadi penjualnya."
gen 3 "Kandidat kedua: Warteg dan Sekolah. Usulan warga yang ini — dua bangunan sekaligus kalau menang."
gen 4 "Kandidat ketiga: Kolam Galatama, usulan Drennvanzz, pemilik Toko Pancing. Kolam lomba mancing di samping tokonya."
gen 5 "Cara votingnya gampang: buka video sebelum ini, like komentar usulan pilihanmu. Like terbanyak yang dibangun. Komentar RUMAH untuk rumahmu — follow Negara Merdu, rumahmu langsung dibangun."
echo "VO VT SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
