/* Negara Merdu — modul "jadwal" (27 Nov 2026).
   JADWAL KENDARAAN PERIODIK — dasar sinkron multiplayer.

   Dulu bus, KRL & mobil digerakkan fisika per frame dari jam LOKAL, jadi
   setiap pemain melihat kendaraan di tempat berbeda. Sekarang perjalanan
   satu kendaraan acuan disimulasikan SEKALI saat muat (langkah tetap DT,
   deterministik: hanya + - * / sqrt & pencarian biner) sampai keadaannya
   BERULANG — hasilnya tabel periodik s(τ), v(τ), a(τ), b(τ). Posisi tiap
   kendaraan di layar = tabel pada τ = (jamBersama + geser_i) mod periode,
   sehingga semua pemain (jam sama) melihat kendaraan di posisi yang sama.

   Kendaraan yang berhenti di lampu merah: kunci perulangan memuat fase
   lampu (langkah mod SIKLUS_LL/DT), jadi periode tabel SELALU kelipatan
   siklus lampu 22 dtk dan geser antarkendaraan juga kelipatan 22 dtk —
   kendaraan mana pun pada τ melihat fase lampu yang sama dengan tiang. */
import { SIKLUS_LL } from "./inti.js";

export const DT_J = 0.1;
const LANGKAH_LL = Math.round(SIKLUS_LL / DT_J); // 220
const Q = 1e4; // kuantisasi keadaan tiap langkah (1e-4): perulangan eksak & tahan beda bit antar-mesin JS

export const kuant = (x) => Math.round(x * Q) / Q;
export const modulo = (x, m) => ((x % m) + m) % m;

/* Simulasikan sampai keadaan berulang.
   st: keadaan awal {s, v, a, b, jarak} (dimutasi).
   langkah(st, n): maju satu DT (langkah ke-n, waktu n*DT).
   kunci(st, n): string keadaan jangkar (mis. "tiba di halte 0") atau null.
     Bila pakaiFase, fase lampu (n mod 220) ikut di kunci.
   Kembalikan tabel { s, v, a, b, n, total, L (waktu per putaran) }. */
export function tabelPeriodik(st, langkah, kunci, { total, pakaiFase = true, maks = 400000 }) {
  const S = [], V = [], A = [], B = [], JR = [], lihat = new Map();
  st.jarak = 0;
  for (let n = 0; n < maks; n++) {
    const k = kunci(st, n);
    if (k !== null) {
      const kk = pakaiFase ? k + "|" + (n % LANGKAH_LL) : k;
      const awal = lihat.get(kk);
      if (awal !== undefined) {
        const m = n - awal, jarak = st.jarak - JR[awal];
        const putaran = Math.max(1, Math.round(jarak / total));
        return {
          s: Float64Array.from(S.slice(awal)), v: Float32Array.from(V.slice(awal)),
          a: Float32Array.from(A.slice(awal)), b: Int16Array.from(B.slice(awal)),
          n: m, n0: awal, total, L: (m * DT_J) / putaran, putaran, kelipatan: pakaiFase ? SIKLUS_LL : DT_J,
        };
      }
      lihat.set(kk, n);
    }
    S.push(st.s); V.push(st.v); A.push(st.a || 0); B.push(st.b === undefined ? -1 : st.b); JR.push(st.jarak);
    const s0 = st.s;
    langkah(st, n);
    st.s = kuant(modulo(st.s, total)); st.v = kuant(st.v);
    let ds = st.s - s0; if (ds < -total / 2) ds += total;
    st.jarak += ds;
  }
  throw new Error("jadwal tidak berulang");
}

/* Sampel tabel pada waktu τ (detik). Mengisi `o` dengan s, v, a, b. */
export function sampel(T, tau, o) {
  const x = tau / DT_J - T.n0, i0 = Math.floor(x), f = x - i0; // n0: tabel mulai di langkah simulasi ke-n0 (fase lampu ikut)
  const i = modulo(i0, T.n), j = (i + 1) % T.n;
  let ds = T.s[j] - T.s[i]; if (ds < -T.total / 2) ds += T.total; else if (ds > T.total / 2) ds -= T.total;
  o.s = modulo(T.s[i] + ds * f, T.total);
  o.v = T.v[i] + (T.v[j] - T.v[i]) * f;
  o.a = T.b[i] === T.b[j] ? T.a[i] + (T.a[j] - T.a[i]) * f : T.a[i];
  o.b = T.b[i];
  return o;
}

/* Geser waktu untuk N kendaraan pada tabel yang sama: kelipatan T.kelipatan
   (22 dtk bila ada lampu), sebisa mungkin tersebar rata sepanjang putaran
   (tabel bisa memuat beberapa putaran; posisi = geser mod L). */
export function geserMerata(T, N, mulai = 0) {
  const per = T.n * DT_J, kel = T.kelipatan, nCalon = Math.max(1, Math.round(per / kel));
  const dipakai = new Set(), hasil = [];
  for (let i = 0; i < N; i++) {
    const sasaran = modulo(mulai + (i * T.L) / N, T.L);
    let terbaik = 0, galat = Infinity;
    for (let c = 0; c < nCalon; c++) {
      if (dipakai.has(c)) continue;
      const fr = modulo(c * kel, T.L), d = Math.min(Math.abs(fr - sasaran), T.L - Math.abs(fr - sasaran));
      if (d < galat - 1e-9) { galat = d; terbaik = c; }
    }
    dipakai.add(terbaik); hasil.push(terbaik * kel);
  }
  return hasil;
}
