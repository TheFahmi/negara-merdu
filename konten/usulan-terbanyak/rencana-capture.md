# Rencana Capture — Video Usulan Terbanyak Negara Merdu

Antri GPU: capture mulai HANYA sesudah produksi drama-warga-baru selesai
(drama_warga_baru.mp4 ada + tidak ada Chrome profil capture aktif di Alienware).
Profil capture sendiri: utcap-profile, basis C:\Users\alienware\utcap (CDP 9333).
Waktu game paksa 'siang' (pinarak_waktu_v2). Renderer wajib ANGLE RTX 3070 Ti.

Koordinat kunci (dari kode game, diverifikasi):
- Blok 1881: sudut (0,-168); Kav 25 (kosong, terakhir) di (77,-91); pusat blok (49,-119).
- Toko Pancing Blok 1882: pusat (133,-119); gedung z lokal 6..14 (sisi utara -z);
  papan owner lokal (-11,-3) -> dunia (122,-122); kolam timur x lokal 17..32.
- Masjid Blok 2285: pusat (385,301); gedung 15x11 di pusat, menara lokal (11,5;-6).
- Taman Blok 1879: pusat (-119,-119); kolam lokal (-14,-12), air mancur (0,0), gazebo (18,16).
- Apartemen Blok 2120 (belum terbangun): pusat (-35,133).
- Istana/Presiden: POS_KADES (6,7;-24,8); framing terbukti Ep8 p1.

Shot (durasi rekam; blok final menyesuaikan durasi VO aktual):
- s0 (PROBE saja): Istana/Presiden — kandidat alternatif S1.
- s1 HOOK: tanah Kav 25 berpagar, kamera rendah di selatan kavling menatap utara
  (70,3.4,-72)->(77,2.2,-91) drift ke (84,3.4,-72). Overlay o1 sejak frame pertama.
- s2: Toko Pancing dari barat-laut (110,5.5,-144)->(138,2.5,-110) drift
  (122,4.5,-140)->(146,2.5,-110): gedung + papan owner + kolam/dermaga. Overlay o2.
- m1: Masjid dari barat-laut (366,6,268)->(388,8,300). Overlay o3 (montage).
- m2: Taman dari utara ( -130,7.5,-156)->(-112,1.5,-116). Overlay o3.
- m3: Apartemen Blok 2120 dari utara (-38,6,96)->(-35,9,133). Overlay o3.
- s4: Udara Blok 1881 (24,54,-172)->(70,0,-96) drift (38,60,-160)->(77,0,-91):
  seluruh blok + sorot kavling terakhir. Overlay o4.
- s5: Istana (6.7,3.4,18)->(6.7,3.4,-25) drift pelan. Overlay o5.

Alur: PROBE (semua segmen 4 dtk, UT_SEGS=s0,s1,s2,m1,m2,m3,s4,s5) -> contact
sheet -> perbaiki framing bila perlu -> rekam penuh -> zip (hanya frame UT) ->
resample nearest-timestamp 24fps -> rakit (VO + overlay per blok) -> cover dari
frame S1 -> ffprobe. Bunuh Chrome utcap-profile sesudahnya (scoped, BUKAN profil lain).
