#!/bin/bash
# Gen VO Pamer Kendaraan GLB. Profil e076e62d (Narator Pinarak) di X99, satu take per segmen.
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
}
gen 1 "Selamat datang di Negara Merdu. Mulai hari ini, semua kendaraan di negara ini resmi tiga dimensi beneran — bukan lagi kotak berjalan."
gen 2 "Ini bus Trans Merdu. Model 3D penuh dengan interior: kursi dua-dua, kursi prioritas, pegangan tangan, dan kabin sopir. Sembilan bus melayani tiga koridor setiap hari."
gen 3 "KRL Merdu juga baru: empat gerbong, interior tempat duduk memanjang, gantungan tangan, dan bogie baru yang kemarin sempat dibilang aneh — sekarang sudah rapi."
gen 4 "Mobil-mobilnya sekarang model 3D semua: sedan, mobil polisi, dan jip. Sedan dan mobil polisi baru saja dibesarkan dua puluh persen — ukurannya sekarang pas di jalan."
gen 5 "Ada ambulans, truk boks, truk bak, dan truk terpal untuk logistik negara."
gen 6 "Sampai yang paling kecil pun dibuatkan modelnya: motor dan becak. Becak Merdu, resmi tiga dimensi."
gen 7 "Semua model ini dibuat satu-satu, lalu dipasang ke dalam game. Kamu juga bisa punya rumah di sini. Follow dan daftar di merdu.id. Yang follow bukan penonton — tapi warga."
echo "VO PK SELESAI"
for f in seg*.wav; do echo -n "$f: "; ffprobe -v error -show_entries format=duration -of csv=p=0 "$f" 2>/dev/null || echo "?"; done
ls -la
