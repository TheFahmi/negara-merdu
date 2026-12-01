# Rencana Capture — Video Dua Warung Negara Merdu

STATUS 1 Des 2026 21:35 WIB: SELESAI. CPU Alienware turun ke
23–26% (batch render chat lain selesai) -> tes s1 124 frame/9,95 dtk
(12,46 fps). Probe ulang: s1/s2/s4/s5 bagus; s3 diperbaiki SEKALI lagi
— dolly dipendekkan (p2 x 228->223, z tetap -137) karena papan gerbang
Madura menutup frame akhir; versi z=-141 dicoba dan DITOLAK (papan
gerbang lebih besar di frame). Rekam penuh 664 frame, fps unik:
s1 13,1 | s2 12,0 | s3 12,6 | s4 14,4 | s5 10,1. Hasil:
dua_warung.mp4 (720x1280, 24fps, 41,000 dtk, 12,9 MB) +
cover_teks.jpg (frame s1_r_0120). BELUM diposting — menunggu Fahmi.

STATUS 1 Des 2026 ±19:00 WIB: SEMUA aset siap KECUALI rekaman penuh.
Capture TERTUNDA: CPU Alienware jenuh (76–80% di 5x cek, 17:45–19:00)
oleh batch render Remotion chat lain (8 proses chrome-headless-shell,
GPU 0%). DILARANG mengganggu render itu. Tes rekam s1 10 dtk hanya
menghasilkan 7 frame (±0,7 fps unik) — jauh di bawah standar produksi
sebelumnya (10,5–13,6 fps unik). Rekam TIDAK dipaksakan.
Chrome capture dwcap-profile sudah dibunuh (8 proses). Semua file
capture sudah ada di Alienware: C:\Users\alienware\dwcap\.

Profil capture: dwcap-profile, basis C:\Users\alienware\dwcap (CDP 9333).
Waktu game paksa 'siang' (pinarak_waktu_v2). Renderer terverifikasi
probe: ANGLE (NVIDIA GeForce RTX 3070 Ti Laptop GPU, Direct3D11).

Fakta terverifikasi 1 Des 2026: 52 warga (GET merdu.id/api/statistik);
Kas Negara Rp10.510.000 (kas-desa/kas.json).
VO terukur: seg1 4,01 | seg2 4,99 | seg3 6,52 | seg4 4,75 | seg5 9,62.
Blok final (blok.json): s1 6,4 | s2 7,0 | s3 8,6 | s4 6,8 | s5 12,2
= 41,0 dtk. Peta VO & overlay sudah dikunci di rakit_dw.sh.

Koordinat dunia (pusat blok = sudut + 49):
- Blok 1883 pusat (217, -119). Warteg di tengah blok, depan -z.
  Warung Madura asal lokal (20,0,-1) -> dunia (237, -120).
  Papan gerbang warteg dunia (226.5, -146); papan gerbang madura
  dunia (237, -132.5) — 7 m di depan etalase madura.
- Sekolah Terpadu Merdu pusat (1729, 301); gerbang + papan nama
  di lokal (0, 4.9, 33.45) -> dunia (1729, 4.9, 334.5), menghadap
  selatan (+z). Gedung utama di utara lahan (z0 lokal -14).

Shot (CFG final di dw_capture_aw.py, SUDAH termasuk perbaikan probe):
- s1 HOOK: udara miring Blok 1883 (254,44,-188)->(242,36,-176),
  pandang (226,1,-118)->(224,1,-118): kedua warung dalam satu blok.
  (Probe awal aim 215 terlalu barat — Madura terpotong; aim digeser
  ke 226 + kamera ditarik mundur.)
- s2 WARTEG: tanah dari jalan masuk utara (204,2.8,-150)->(211,2.6,-142),
  pandang (217,2.5,-119). Probe BAGUS: papan + etalase terbaca.
- s3 MADURA: dolly di halaman depan (209,2.4,-137)->(228,2.4,-137),
  pandang (216,2.2,-120)->(237,2.3,-120.5). (Probe awal dari jalan
  utara MENABRAK papan gerbang warteg di (226.5,-146) — jalur dipindah
  ke selatan garis papan, z -137; papan madura jadi foreground kanan.)
- s4 SEKOLAH: dari selatan gerbang (1714,4.2,358)->(1724,4.6,350),
  pandang (1729,5.0,330)->(1730,5.2,328): gerbang + papan nama +
  gedung kaca. (Probe awal terlalu dekat — hanya fasad atas yang
  terlihat, papan gerbang di luar frame; kamera dimundurkan.)
- s5 PENUTUP: udara Blok 1881 (10,58,-150)->(60,0,-110) drift
  (30,62,-138)->(77,0,-91). Probe BAGUS (pola sama voting s5).

CATATAN: perbaikan s1/s3/s4 BELUM sempat di-probe ulang karena
kontensi CPU — saat lanjut, probe dulu (probe_dw.bat), cek contact
sheet, baru rekam penuh.

LANGKAH LANJUT (saat CPU Alienware longgar, cek < ±40%):
1. aw_launch_dw.ps1 (Chrome dwcap-profile, CDP 9333).
2. aw_run_dw.ps1 (rekam penuh s1-s5 -> frames/ + meta.json).
3. zip_dw.py frames frames_dw.zip -> scp pulang -> ekstrak ke
   frames_aw/ di folder ini.
4. python3 resample_dw.py (blok.json sudah final).
5. bash rakit_dw.sh -> dua_warung.mp4 (41,0 dtk).
6. Cover: ambil frame s1 dari frames_dwr -> python3 buat_cover_dw.py
   <frame>. Judul "DUA WARUNG BERDIRI", sub "Satu blok, usulan warga".
7. Cek frame batas segmen + ffprobe. Bunuh Chrome dwcap-profile
   (aw_kill_dw.ps1). JANGAN posting.
