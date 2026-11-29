/* Negara Merdu — modul "dompet" (29 Nov 2026).
   DOMPET WARGA: Kartu Merdu (saldo, tap naik bus/KRL, riwayat perjalanan),
   misi harian dan pekerjaan. Data disimpan di perangkat (localStorage) per
   akun warga (tamu punya dompet sendiri). Modul lain melapor kejadian lewat
   lapor(jenis, data) — misi & pekerjaan mendengarkannya. */
import { $ } from "./inti.js";
import { sesi } from "./ui.js";
import { KAIT_PERJALANAN } from "./transportasi.js";

export const TARIF = { bus: 3500, kereta: 5000 };
const SALDO_AWAL = 50000;
const RIWAYAT_MAKS = 30;

const rupiah = (n) => "Rp " + Math.round(n).toLocaleString("id-ID");
export { rupiah };
function kunciSimpan() { return "merdu_dompet_v1:" + ((sesi.saya && sesi.saya.username) || "tamu"); }
let data = null, kunciAktif = "";
function bawaan() {
  return { saldo: SALDO_AWAL, riwayat: [], mutasi: [], perjalanan: 0, km: 0, misi: null, kerja: null, nomor: nomorKartu() };
}
function nomorKartu() { let s = "6032"; for (let i = 0; i < 12; i++) s += Math.floor(Math.random() * 10); return s; }
export function dompet() {
  const k = kunciSimpan();
  if (data && k === kunciAktif) return data;
  kunciAktif = k;
  try { data = Object.assign(bawaan(), JSON.parse(localStorage.getItem(k) || "null") || {}); } catch (e) { data = bawaan(); }
  return data;
}
export function simpan() { try { localStorage.setItem(kunciAktif, JSON.stringify(data)); } catch (e) { /* penuh / mode privat */ } }

/* ---------- saldo ---------- */
export function ubahSaldo(n, ket) {
  const d = dompet();
  d.saldo += n;
  d.mutasi.unshift({ n, ket, w: Date.now() }); d.mutasi.length = Math.min(d.mutasi.length, RIWAYAT_MAKS);
  simpan(); segarkanBilaTerbuka();
}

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
  if (d.saldo < tarif) return "Saldo Kartu Merdu kurang (" + rupiah(d.saldo) + ", tarif " + rupiah(tarif) + "). Isi saldo dengan misi harian atau bekerja.";
  return null;
};
KAIT_PERJALANAN.naik = ({ jenis, rute, asal }) => {
  const tarif = TARIF[jenis] || 0;
  ubahSaldo(-tarif, "Tap " + (jenis === "bus" ? rute : "KRL Merdu") + " · " + asal);
  toast("Tap Kartu Merdu ✓  " + rupiah(tarif) + " · sisa " + rupiah(dompet().saldo));
  lapor("naik", { jenis, rute, asal });
};
KAIT_PERJALANAN.turun = ({ jenis, asal, tujuan, jarak, durasi }) => {
  const d = dompet();
  d.riwayat.unshift({ jenis, asal, tujuan, km: jarak / 1000, mnt: durasi / 60, w: Date.now() });
  d.riwayat.length = Math.min(d.riwayat.length, RIWAYAT_MAKS);
  d.perjalanan++; d.km += jarak / 1000;
  simpan(); segarkanBilaTerbuka();
  toast("Perjalanan selesai · " + asal + " → " + tujuan + " · " + (jarak / 1000).toFixed(1).replace(".", ",") + " km");
  lapor("turun", { jenis, asal, tujuan, jarak, durasi });
};

/* ---------- panel ---------- */
const TAB = { kartu: gambarKartu };
export function daftarTab(nama, fn) { TAB[nama] = fn; const b = document.querySelector('#seg-dompet [data-tab="' + nama + '"]'); if (b) b.hidden = false; }
let tabAktif = "kartu";
const jamTgl = (w) => new Date(w).toLocaleString("id-ID", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
function gambarKartu(el) {
  const d = dompet(), nama = sesi.saya ? "@" + sesi.saya.username : "Tamu";
  let h = '<div class="kartu-merdu"><div class="km-merek">KARTU MERDU · TRANS MERDU & KRL</div>' +
    '<div class="km-saldo">' + rupiah(d.saldo) + '</div><div class="km-sub">Saldo · ' + esc(nama) + '</div>' +
    '<div class="km-nomor">' + d.nomor.replace(/(\d{4})/g, "$1 ").trim() + '</div></div>';
  h += '<div class="dompet-ringkas"><div><b>' + d.perjalanan + '</b>perjalanan</div><div><b>' + d.km.toFixed(1).replace(".", ",") + '</b>km</div>' +
    '<div><b>' + rupiah(TARIF.bus).replace("Rp ", "") + '</b>tarif bus</div></div>';
  h += '<div class="dompet-judul">Riwayat perjalanan</div>';
  if (!d.riwayat.length) h += '<div class="dompet-kosong">Belum ada perjalanan. Naik bus di halte atau KRL di stasiun, lalu turun di tujuan.</div>';
  for (const r of d.riwayat.slice(0, 12)) {
    h += '<div class="dompet-baris"><span>' + esc(r.asal) + ' → ' + esc(r.tujuan) + '<small>' + (r.jenis === "bus" ? "Bus" : "KRL") + " · " + jamTgl(r.w) + '</small></span>' +
      '<span class="nilai">' + r.km.toFixed(1).replace(".", ",") + ' km<small>' + Math.max(1, Math.round(r.mnt)) + ' mnt</small></span></div>';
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
export function aturLencana(ada) { const l = $("#lencana-dompet"); if (l) l.hidden = !ada; }
document.querySelectorAll("#seg-dompet button").forEach((b) => {
  if (!TAB[b.dataset.tab]) b.hidden = true; // tab yang belum terdaftar disembunyikan
  b.addEventListener("click", () => bukaTab(b.dataset.tab));
});
$("#tombol-dompet").addEventListener("click", () => {
  const p = $("#panel-dompet"); p.hidden = !p.hidden;
  if (!p.hidden) { $("#panel-menu").hidden = true; $("#panel-chat").hidden = true; gambar(); }
});
$("#tombol-tutup-dompet").addEventListener("click", () => { $("#panel-dompet").hidden = true; });
setInterval(segarkanBilaTerbuka, 5000); // ganti akun / misi berjalan
