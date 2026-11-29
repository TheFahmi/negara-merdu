/* Negara Merdu — modul "dompet" (29 Nov 2026).
   DOMPET WARGA: Kartu Merdu (saldo, tap naik bus/KRL, riwayat perjalanan),
   misi harian, pekerjaan, belanja.

   DUA MODE:
   - Warga masuk akun -> DOMPET DI SERVER (GET /api/dompet, POST
     /api/dompet/aksi). Klien tidak pernah mengirim jumlah uang: hanya jenis
     aksi (tap, upah kurir, klaim misi, beli es teh) — nominal ditentukan
     server, jadi saldo tidak bisa diakali dan ikut pindah ke HP lain.
   - Tamu -> dompet lokal di perangkat (localStorage), nominal dari tabel
     yang sama di bawah.
   Modul lain melapor kejadian lewat lapor(jenis, data) — misi mendengarkan. */
import { $ } from "./inti.js";
import { sesi } from "./ui.js";
import { KAIT_PERJALANAN } from "./transportasi.js";

export const TARIF = { bus: 3500, kereta: 3000 };
/* Nominal upah — SAMA dengan Upah di goserver/internal/dompet/dompet.go (mode tamu memakai ini). */
export const UPAH = { kurir: 5000, kurir_cepat: 6000, sampah: 500, bersih_bonus: 2000, kondektur: 1000, pemandu: 2000, pemandu_bonus: 2000 };
const SALDO_AWAL = 25000;
const RIWAYAT_MAKS = 30;

const rupiah = (n) => "Rp " + Math.round(n).toLocaleString("id-ID");
export { rupiah };
export const modeServer = () => !!(sesi.token && sesi.saya);

/* ---------- penyimpanan ---------- */
let data = null, kunciAktif = "";
function bawaan() { return { saldo: SALDO_AWAL, riwayat: [], mutasi: [], perjalanan: 0, km: 0, misi: null, tas: [], nomor: nomorKartu(), server: false }; }
function nomorKartu() { let s = "6032"; for (let i = 0; i < 12; i++) s += Math.floor(Math.random() * 10); return s; }
function kunciSimpan() { return (modeServer() ? "srv:" : "lokal:") + ((sesi.saya && sesi.saya.username) || "tamu"); }
export function dompet() {
  const k = kunciSimpan();
  if (data && k === kunciAktif) return data;
  kunciAktif = k;
  if (modeServer()) {
    // misi (kemajuan) tetap di perangkat; angka uang dari server
    let misi = null; try { misi = JSON.parse(localStorage.getItem("merdu_misi_v1:" + sesi.saya.username) || "null"); } catch (e) { /* rusak */ }
    data = Object.assign(bawaan(), { server: true, saldo: 0, nomor: "", misi, dimuat: false });
    muatServer();
  } else {
    try { data = Object.assign(bawaan(), JSON.parse(localStorage.getItem("merdu_dompet_v1:" + ((sesi.saya && sesi.saya.username) || "tamu")) || "null") || {}); } catch (e) { data = bawaan(); }
  }
  return data;
}
export function simpan() {
  try {
    if (data.server) localStorage.setItem("merdu_misi_v1:" + sesi.saya.username, JSON.stringify(data.misi));
    else localStorage.setItem("merdu_dompet_v1:" + ((sesi.saya && sesi.saya.username) || "tamu"), JSON.stringify(data));
  } catch (e) { /* penuh / mode privat */ }
}

/* ---------- server ---------- */
const hdr = () => ({ "Content-Type": "application/json", Authorization: "Bearer " + sesi.token });
function terapkanServer(d, j) {
  d.saldo = j.saldo; d.nomor = j.nomor; d.perjalanan = j.perjalanan; d.km = j.km;
  d.mutasi = j.mutasi || []; d.riwayat = j.riwayat || []; d.tas = j.tas || [];
  d.tglServer = j.tgl; d.misiHari = j.misi_hari || []; d.klaim = j.klaim || []; d.upahHari = j.upah_hari || 0;
  d.dimuat = true;
}
export async function muatServer() {
  const d = data; if (!d || !d.server) return;
  try {
    const r = await fetch("/api/dompet", { headers: hdr() });
    if (!r.ok) return;
    terapkanServer(d, await r.json());
    lapor("dompet-dimuat", {});
    segarkanBilaTerbuka();
  } catch (e) { /* luring: coba lagi saat panel dibuka */ }
}
/* POST aksi; lempar Error(pesan) bila ditolak. Saldo cache diperbarui. */
export async function aksiServer(body) {
  const r = await fetch("/api/dompet/aksi", { method: "POST", headers: hdr(), body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({}));
  if (!r.ok || !j.ok) throw new Error(j.error || "Gagal terhubung ke server");
  const d = dompet();
  if (typeof j.saldo === "number") d.saldo = j.saldo;
  if (j.tas) d.tas = j.tas;
  clearTimeout(aksiServer.t); aksiServer.t = setTimeout(muatServer, 1500); // segarkan mutasi & riwayat
  segarkanBilaTerbuka();
  return j;
}

/* ---------- saldo (mode lokal) ---------- */
function ubahLokal(n, ket) {
  const d = dompet();
  d.saldo += n;
  d.mutasi.unshift({ n, ket, w: Date.now() }); d.mutasi.length = Math.min(d.mutasi.length, RIWAYAT_MAKS);
  simpan(); segarkanBilaTerbuka();
}

/* Upah pekerjaan: kembalikan nominal yang dibayar (0 bila ditolak). */
export async function bayarUpah(jenis, ket) {
  if (modeServer()) {
    try { const j = await aksiServer({ jenis: "upah", kerja: jenis, ket }); lapor("kerja", { n: j.n }); return j.n; }
    catch (e) { toast(e.message); return 0; }
  }
  const n = UPAH[jenis] || 0; ubahLokal(n, ket); lapor("kerja", { n }); return n;
}
/* Klaim hadiah misi: {n, bonus} atau null. */
export async function klaimMisi(id, hadiah, judul, bonusLokal) {
  if (modeServer()) {
    try { const j = await aksiServer({ jenis: "misi", id }); const d = dompet(); d.klaim = (d.klaim || []).concat(id, j.bonus ? ["bonus"] : []); return { n: j.n, bonus: j.bonus }; }
    catch (e) { toast(e.message); return null; }
  }
  ubahLokal(hadiah, "Hadiah misi: " + judul);
  if (bonusLokal) ubahLokal(bonusLokal, "Bonus 3 misi harian");
  return { n: hadiah, bonus: !!bonusLokal };
}
/* Belanja: {barang, tas} atau null. KATALOG lokal ada di belanja.js. */
export async function beliBarang(b) {
  if (modeServer()) {
    try { return await aksiServer({ jenis: "beli", barang: b.id }); } catch (e) { toast(e.message); return null; }
  }
  const d = dompet(), ada = d.tas.find((x) => x.barang === b.id);
  if (ada && ada.jumlah >= b.maks) { toast(b.maks === 1 ? "Kamu sudah punya " + b.nama : "Tas penuh untuk " + b.nama); return null; }
  if (d.saldo < b.harga) { toast("Saldo Kartu Merdu kurang untuk membeli " + b.nama); return null; }
  ubahLokal(-b.harga, "Beli " + b.nama);
  if (ada) ada.jumlah++; else d.tas.push({ barang: b.id, jumlah: 1 });
  simpan(); return { barang: b, tas: d.tas };
}
export async function pakaiBarang(b) {
  if (modeServer()) {
    try { return await aksiServer({ jenis: "pakai", barang: b.id }); } catch (e) { toast(e.message); return null; }
  }
  const d = dompet(), ada = d.tas.find((x) => x.barang === b.id);
  if (!ada || ada.jumlah < 1) return null;
  ada.jumlah--; d.tas = d.tas.filter((x) => x.jumlah > 0); simpan(); segarkanBilaTerbuka();
  return { barang: b, tas: d.tas };
}
/* Iuran gotong royong ke fasilitas (hanya warga bersesi; masuk Kas Pajak Warga). */
export async function iuran(kunci, n) {
  if (!modeServer()) { toast("Masuk pakai Kartu Warga Negara dulu untuk ikut iuran"); return null; }
  try { const j = await aksiServer({ jenis: "iuran", kunci, n }); lapor("iuran", { kunci, n }); return j; } catch (e) { toast(e.message); return null; }
}
export function jumlahDiTas(id) { const x = dompet().tas.find((t) => t.barang === id); return x ? x.jumlah : 0; }

/* ---------- toast ---------- */
let toastTimer = null;
export function toast(teks, lama) {
  const el = $("#toast-dompet"); if (!el) return;
  el.textContent = teks; el.hidden = false;
  el.style.animation = "none"; void el.offsetWidth; el.style.animation = "";
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.hidden = true; }, lama || 3200);
}

/* ---------- pendengar kejadian (misi, pekerjaan) ---------- */
const PENDENGAR = [];
export function dengar(fn) { PENDENGAR.push(fn); }
export function lapor(jenis, d) { for (const f of PENDENGAR) { try { f(jenis, d || {}); } catch (e) { /* satu pendengar rusak jangan hentikan lainnya */ } } }

/* ---------- Kartu Merdu: tap masuk / keluar ---------- */
KAIT_PERJALANAN.cek = (jenis) => {
  const d = dompet(), tarif = TARIF[jenis] || 0;
  if (d.server && !d.dimuat) return null; // belum termuat: server yang memutuskan saat tap
  if (d.saldo < tarif) return "Saldo Kartu Merdu kurang (" + rupiah(d.saldo) + ", tarif " + rupiah(tarif) + "). Isi saldo dengan misi harian atau bekerja.";
  return null;
};
KAIT_PERJALANAN.naik = ({ jenis, rute, asal }) => {
  const tarif = TARIF[jenis] || 0;
  if (modeServer()) {
    aksiServer({ jenis: "tap", kendaraan: jenis, asal })
      .then((j) => toast("Tap Kartu Merdu berhasil · " + rupiah(j.tarif) + " · sisa " + rupiah(j.saldo)))
      .catch((e) => toast("Tap gagal: " + e.message));
  } else {
    ubahLokal(-tarif, "Tap " + (jenis === "bus" ? rute : "KRL Merdu") + " · " + asal);
    toast("Tap Kartu Merdu berhasil · " + rupiah(tarif) + " · sisa " + rupiah(dompet().saldo));
  }
  lapor("naik", { jenis, rute, asal });
};
KAIT_PERJALANAN.turun = ({ jenis, asal, tujuan, jarak, durasi }) => {
  const d = dompet(), km = jarak / 1000, mnt = durasi / 60;
  if (modeServer()) aksiServer({ jenis: "turun", kendaraan: jenis, asal, tujuan, km, mnt }).catch(() => {});
  else {
    d.riwayat.unshift({ jenis, asal, tujuan, km, mnt, w: Date.now() });
    d.riwayat.length = Math.min(d.riwayat.length, RIWAYAT_MAKS);
    d.perjalanan++; d.km += km; simpan();
  }
  segarkanBilaTerbuka();
  toast("Perjalanan selesai · " + asal + " → " + tujuan + " · " + km.toFixed(1).replace(".", ",") + " km");
  lapor("turun", { jenis, asal, tujuan, jarak, durasi });
};

/* ---------- panel ---------- */
const TAB = { kartu: gambarKartu };
export function daftarTab(nama, fn) { TAB[nama] = fn; const b = document.querySelector('#seg-dompet [data-tab="' + nama + '"]'); if (b) b.hidden = false; }
let tabAktif = "kartu";
const BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
/* w: milidetik (mode lokal) atau "YYYY-MM-DD HH:MM:SS" WIB (server) */
export function jamTgl(w) {
  if (typeof w === "string") { const m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})/.exec(w); return m ? +m[3] + " " + BULAN[+m[2] - 1] + ", " + m[4] + "." + m[5] : w; }
  return new Date(w).toLocaleString("id-ID", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}
export const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function gambarKartu(el) {
  const d = dompet(), nama = sesi.saya ? "@" + sesi.saya.username : "Tamu";
  if (d.server && !d.dimuat) { el.innerHTML = '<div class="dompet-kosong">Memuat Kartu Merdu dari server…</div>'; muatServer(); return; }
  let h = '<div class="kartu-merdu"><div class="km-merek">KARTU MERDU · TRANS MERDU & KRL</div>' +
    '<div class="km-saldo">' + rupiah(d.saldo) + '</div><div class="km-sub">Saldo · ' + esc(nama) + (d.server ? " · tersimpan di akun" : " · tersimpan di perangkat ini") + '</div>' +
    '<div class="km-nomor">' + String(d.nomor).replace(/(\d{4})/g, "$1 ").trim() + '</div></div>';
  h += '<div class="dompet-ringkas"><div><b>' + d.perjalanan + '</b>perjalanan</div><div><b>' + (+d.km).toFixed(1).replace(".", ",") + '</b>km</div>' +
    '<div><b>' + rupiah(TARIF.bus).replace("Rp ", "") + '</b>tarif bus</div></div>';
  h += '<div class="dompet-kosong">Tarif bus & KRL serta PPN 11% belanja masuk ke Kas Pajak Warga untuk pembangunan negara (lihat Menu → Pembangunan).</div>';
  if (!d.server) h += '<div class="dompet-kosong">Masuk pakai Kartu Warga Negara supaya saldo tersimpan di akunmu dan ikut ke HP lain.</div>';
  h += '<div class="dompet-judul">Riwayat perjalanan</div>';
  if (!d.riwayat.length) h += '<div class="dompet-kosong">Belum ada perjalanan. Naik bus di halte atau KRL di stasiun, lalu turun di tujuan.</div>';
  for (const r of d.riwayat.slice(0, 12)) {
    h += '<div class="dompet-baris"><span>' + esc(r.asal) + ' → ' + esc(r.tujuan) + '<small>' + (r.jenis === "bus" ? "Bus" : "KRL") + " · " + jamTgl(r.w) + '</small></span>' +
      '<span class="nilai">' + (+r.km).toFixed(1).replace(".", ",") + ' km<small>' + Math.max(1, Math.round(r.mnt)) + ' mnt</small></span></div>';
  }
  h += '<div class="dompet-judul">Mutasi saldo</div>';
  if (!d.mutasi.length) h += '<div class="dompet-kosong">Saldo awal ' + rupiah(SALDO_AWAL) + ' dari Pemerintah Negara Merdu.</div>';
  for (const m of d.mutasi.slice(0, 10)) {
    h += '<div class="dompet-baris"><span>' + esc(m.ket) + '<small>' + jamTgl(m.w) + '</small></span><span class="nilai ' + (m.n < 0 ? "minus" : "plus") + '">' + (m.n < 0 ? "−" : "+") + rupiah(Math.abs(m.n)) + '</span></div>';
  }
  el.innerHTML = h;
}
function gambar() { const el = $("#isi-dompet"); if (el && TAB[tabAktif]) TAB[tabAktif](el); }
export function segarkanBilaTerbuka() { const p = $("#panel-dompet"); if (p && !p.hidden) gambar(); }
export function bukaTab(nama) {
  tabAktif = nama;
  document.querySelectorAll("#seg-dompet button").forEach((b) => b.classList.toggle("aktif", b.dataset.tab === nama));
  gambar();
}
export function bukaDompet(tab) { const p = $("#panel-dompet"); p.hidden = false; $("#panel-menu").hidden = true; $("#panel-chat").hidden = true; bukaTab(tab || tabAktif); }
export function aturLencana(ada) { const l = $("#lencana-dompet"); if (l) l.hidden = !ada; }
document.querySelectorAll("#seg-dompet button").forEach((b) => {
  if (!TAB[b.dataset.tab]) b.hidden = true; // tab yang belum terdaftar disembunyikan
  b.addEventListener("click", () => bukaTab(b.dataset.tab));
});
$("#tombol-dompet").addEventListener("click", () => {
  const p = $("#panel-dompet"); p.hidden = !p.hidden;
  if (!p.hidden) { $("#panel-menu").hidden = true; $("#panel-chat").hidden = true; if (dompet().server) muatServer(); gambar(); }
});
$("#tombol-tutup-dompet").addEventListener("click", () => { $("#panel-dompet").hidden = true; });
setInterval(() => { dompet(); segarkanBilaTerbuka(); }, 5000); // ganti akun / misi berjalan
