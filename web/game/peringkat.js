/* Negara Merdu — modul "peringkat" (29 Nov 2026).
   PERINGKAT WARGA MINGGUAN (Dompet -> Top): 10 besar sejak Senin 00:00 WIB
   untuk Pekerja Terajin (upah), Penjelajah (km naik bus/KRL), Pemburu Misi
   (misi harian) dan Dermawan (iuran gotong royong) + posisimu sendiri.
   Data dari GET /api/peringkat (server menghitung dengan RANK()). */
import { sesi } from "./ui.js";
import { daftarTab, esc, rupiah, segarkanBilaTerbuka } from "./dompet.js";

const KATEGORI = [
  { id: "kerja", pendek: "Kerja", judul: "Pekerja Terajin", fmt: (n) => rupiah(n) },
  { id: "km", pendek: "Jelajah", judul: "Penjelajah Kota", fmt: (n) => n.toFixed(1).replace(".", ",") + " km" },
  { id: "misi", pendek: "Misi", judul: "Pemburu Misi", fmt: (n) => Math.round(n) + " misi" },
  { id: "iuran", pendek: "Dermawan", judul: "Warga Dermawan", fmt: (n) => rupiah(n) },
];
let data = null, dimuat = 0, pilih = "kerja";
async function muat() {
  try {
    const r = await fetch("/api/peringkat", sesi.token ? { headers: { Authorization: "Bearer " + sesi.token } } : undefined);
    if (r.ok) { data = await r.json(); dimuat = Date.now(); segarkanBilaTerbuka(); }
  } catch (e) { /* luring */ }
}
const tglID = (s) => { const [y, m, d] = s.split("-"); return +d + " " + ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"][+m - 1] + " " + y; };
daftarTab("top", (el) => {
  if (!data || Date.now() - dimuat > 30000) muat();
  if (!data) { el.innerHTML = '<div class="dompet-kosong">Memuat peringkat…</div>'; return; }
  const K = KATEGORI.find((k) => k.id === pilih), d = data[pilih] || { top: [] };
  let h = '<div class="seg seg-top">' + KATEGORI.map((k) => '<button type="button" data-k="' + k.id + '" class="' + (k.id === pilih ? "aktif" : "") + '">' + k.pendek + "</button>").join("") + "</div>";
  h += '<div class="dompet-judul">' + K.judul + " · minggu ini (sejak Senin " + tglID(data.sejak) + ")</div>";
  if (!d.top.length) h += '<div class="dompet-kosong">Belum ada yang masuk peringkat minggu ini. Jadilah yang pertama!</div>';
  d.top.forEach((b, i) => {
    const saya = sesi.saya && b.u === sesi.saya.username;
    h += '<div class="baris-top' + (saya ? " saya" : "") + (i < 3 ? " podium p" + (i + 1) : "") + '"><span class="no-top">' + (i + 1) + '</span><span class="u-top">@' + esc(b.u) + '</span><span class="nilai">' + K.fmt(b.nilai) + "</span></div>";
  });
  if (sesi.saya) {
    h += d.saya_rank ? '<div class="dompet-kosong">Posisimu: #' + d.saya_rank + " · " + K.fmt(d.saya) + "</div>"
      : '<div class="dompet-kosong">Kamu belum punya nilai di kategori ini minggu ini.</div>';
  } else h += '<div class="dompet-kosong">Masuk pakai Kartu Warga Negara supaya namamu bisa masuk peringkat.</div>';
  el.innerHTML = h;
  el.querySelectorAll(".seg-top button").forEach((b) => b.addEventListener("click", () => { pilih = b.dataset.k; segarkanBilaTerbuka(); }));
});
