/* Negara Merdu — modul "jamBersama" (27 Nov 2026).
   JAM DUNIA BERSAMA: semua pemain memakai satu jam yang sama (jam server),
   supaya bus, KRL, mobil dan lampu lalu lintas berada di posisi/fase yang
   SAMA di layar setiap pemain. Jam lokal (performance.now) dikoreksi dengan
   selisih terhadap jam server, diukur lewat /api/waktu dengan koreksi RTT
   (ambil sampel ber-RTT terkecil). Fallback: header Date (resolusi 1 detik),
   lalu jam perangkat (Date.now) bila server tak terjangkau.

   tBersama() mengembalikan detik sejak EPOH_DUNIA (float64: presisi ~1e-8 s
   selama puluhan tahun, jadi tidak perlu dibungkus). */

const EPOH_DUNIA = Date.UTC(2026, 10, 1); // 1 Nov 2026 00:00 UTC
let selisihMs = 0;      // jamServer - (performance.timeOrigin + performance.now())
let rttTerbaik = Infinity;
let sudahSinkron = false;
let sampelDiambil = 0;

function jamLokalMs() { return performance.timeOrigin + performance.now(); }

async function ambilSampel() {
  const t0 = jamLokalMs();
  let ms = NaN;
  try {
    const r = await fetch("/api/waktu?_=" + Math.round(t0), { cache: "no-store" });
    const t1 = jamLokalMs();
    const h = r.headers.get("X-Waktu-Ms");
    if (h) ms = Number(h);
    if (!Number.isFinite(ms) && r.ok) { try { ms = Number((await r.json()).ms); } catch (e) { /* bukan JSON */ } }
    let akurasi = t1 - t0;
    if (!Number.isFinite(ms)) { // server lama: header Date (detik penuh)
      const d = Date.parse(r.headers.get("Date") || "");
      if (!Number.isFinite(d)) return;
      ms = d + 500; akurasi += 1000;
    }
    if (akurasi < rttTerbaik) {
      rttTerbaik = akurasi;
      selisihMs = ms - (t0 + t1) / 2; // server menjawab kira-kira di tengah perjalanan pulang-pergi
      sudahSinkron = true;
    }
  } catch (e) { /* luring: tetap pakai jam perangkat */ }
}

/** Mulai sinkronisasi: 5 sampel di awal, lalu ulang tiap 2 menit (drift jam perangkat). */
export function mulaiJamBersama() {
  if (sampelDiambil) return;
  selisihMs = Date.now() - jamLokalMs(); // awal: jam perangkat (biasanya sudah NTP)
  const serial = async (n) => { for (let i = 0; i < n; i++) { sampelDiambil++; await ambilSampel(); } };
  serial(5);
  setInterval(() => { rttTerbaik = Math.max(rttTerbaik * 1.5, 40); serial(3); }, 120000);
}

/** Detik dunia bersama (sama untuk semua pemain, ±RTT/2). */
export function tBersama() {
  return (jamLokalMs() + selisihMs - EPOH_DUNIA) / 1000;
}
export function jamSudahSinkron() { return sudahSinkron; }
/** Milidetik epoch (Date.now versi jam server). */
export function msBersama() { return jamLokalMs() + selisihMs; }
