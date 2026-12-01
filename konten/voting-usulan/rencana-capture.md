# Rencana Capture — Video Voting Usulan Negara Merdu

Profil capture: vtcap-profile, basis C:\Users\alienware\vtcap (CDP 9333).
Waktu game paksa 'siang' (pinarak_waktu_v2). Renderer wajib ANGLE RTX 3070 Ti.
GPU Alienware kosong saat mulai (0%, 416 MiB).

Fakta terverifikasi 1 Des 2026: 51 warga (GET merdu.id/api/statistik);
Kas Negara Rp10.510.000 (kas-desa/kas.json).
VO terukur: seg1 4,51 | seg2 4,50 | seg3 5,12 | seg4 5,93 | seg5 10,63.
Blok final: s1 6,2 | s2 6,0 | s3 6,6 | s4 7,4 | s5 12,4 = 38,6 dtk.

Shot (kamera terbukti dari probe):
- s1 HOOK: Istana push-in (6.7,3.4,18)->(6.7,3.4,-25), drift (6.7,3.0,2).
  Istana GLB baru + karpet merah + Presiden. Overlay o1 sejak frame pertama.
- s2 KANDIDAT 1: kavling kosong berpagar Blok 2121 Kav 25 (77,161) —
  kamera (70,3.4,180)->(77,2.2,161) drift (84,3.4,180). CATATAN: Kav 25
  Blok 1881 SUDAH jadi rumah warga #50 (@_ramadhan_vibes.2026_), jadi shot
  lahan kosong pindah ke Blok 2121 (blok warga #51, kavling lain kosong).
- s3 KANDIDAT 2: lahan Apartemen Blok 2120 (-38,6,96)->(-35,9,133) —
  lahan pembangunan berpagar + papan. Overlay o3.
- s4 KANDIDAT 3: Toko Pancing Blok 1882 (110,5.5,-144)->(138,2.5,-110)
  drift (122,4.5,-140)->(146,2.5,-110): gedung + papan harga umpan + kolam.
- s5 PENUTUP: udara Blok 1881 (10,58,-150)->(60,0,-110) drift
  (30,62,-138)->(77,0,-91): deretan rumah warga. Overlay o5.

Alur: PROBE s1-s5 (4 dtk) -> contact sheet -> probe e1/e2 (gagal: kolam &
plaza) -> probe e3 Blok 2121 (OK) -> rekam penuh -> zip -> resample
nearest-timestamp 24fps -> rakit (VO + overlay per blok) -> cover dari
frame S1 -> ffprobe. Bunuh Chrome vtcap-profile sesudahnya.
