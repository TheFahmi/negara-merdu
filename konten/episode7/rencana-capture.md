# Rencana Capture Episode 7 — Negara Merdu (FORMULA BARU)

Target: video 720×1280, 24fps, total 35–45 detik. Potongan cepat, tidak ada shot > ±8 detik.
Hook tampil sejak frame pertama. Tanpa minterpolate, tanpa setpts; audio atempo ≤±1,15.

## Resep standar (wajib)
- Bunuh SEMUA instance Chrome capture lama di Alienware; tepat satu instance bersih, profil sendiri, CDP 9333.
- Verifikasi renderer WebGL = ANGLE (NVIDIA GeForce RTX 3070 Ti Laptop GPU, Direct3D11) — BUKAN SwiftShader.
- Kota penuh (48 warga), bayangan ON.
- Kamera digerakkan animator rAF di dalam halaman mengikuti jadwal segmen.
- Screencast bebas bertimestamp; rakit dengan resample timestamp-terdekat ke 24fps, duplikasi frame murni.
- Sesudah produksi: bunuh semua browser capture.

## Jadwal shot (disesuaikan dengan durasi VO aktual: seg1 5,28 · seg2 15,70 · seg3 10,32 · seg4 4,03 dtk; total target ±38,7 dtk)
- **S1 — HOOK (0–6 dtk):** close-up dua rumah terbaru Blok 1881 (Kav 22 @jr.natharaa & Kav 23 @sintira_sintira) dengan papan nama terlihat. Kamera nyaris diam (drift sangat pelan diperbolehkan), 6 detik. Overlay o1_hook.png ("KOMENTAR 'RUMAH'" + "rumahmu langsung dibangun") sejak frame pertama. Audio: VO seg1. Frame terbaik S1 menjadi cover (buat_cover7.py).
- **S2 — ABSEN (6–21,7 dtk):** orbit pendek rumah #47 (±7,85 dtk, overlay o2_label47.png), potong ke orbit pendek rumah #48 (±7,85 dtk, overlay o3_label48.png). Audio: VO seg2.
- **S3 — MONTAGE KENDARAAN (21,7–32,7 dtk):** tiga potongan cepat ±3,7 dtk: bus Trans Merdu melintas/berhenti di halte, KRL melintas/berhenti di stasiun, mobil GLB di jalan arteri. Overlay o4_statistik.png ("48 WARGA · Kas Negara Rp7.340.000"). Audio: VO seg3.
- **S4 — PENUTUP (32,7–38,7 dtk):** shot Presiden di depan Istana Negara / plaza, kamera diam atau mundur pelan (±6 dtk). Overlay o5_cta.png ("KOMENTAR: RUMAH" + catchphrase). Audio: VO seg4.

## Rakit
- Per segmen: resample ke 24fps sesuai durasi blok VO (atempo audio ≤±1,15 bila perlu), burn overlay per jadwal, gabung, loudness konsisten dengan episode sebelumnya.
- Verifikasi ffprobe: 720×1280, 24fps, durasi 35–45 dtk; hitung fps unik per segmen dari frame sumber.
- Cover: buat_cover7.py <frame S1> → cover_teks.jpg (judul "ABSEN WARGA 47–48", sub "Komentar RUMAH = dapat rumah", pita hijau 46,93,67 + lis emas 217,164,65, teks fit ≤ lebar−96px).

## Status akses
- Alienware: akses remote PUTUS per 27 Nov 2026 22:47 WIB (SSH connection reset). Percobaan ulang berkala selama persiapan (maks 4×, jeda ±15 menit) lewat episode6/aw_ssh.sh.
