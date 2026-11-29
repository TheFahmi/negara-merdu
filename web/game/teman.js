/* Negara Merdu — modul "teman" (29 Nov 2026).
   TEMAN & PANGGIL (Dompet -> Teman): tambah teman (cari @username atau dari
   warga online di dekatmu), lihat siapa yang online & sedang di mana
   (jalan kaki, naik bus/KRL, berkendara, di dalam rumah), lalu Datangi
   (pindah ke dekatnya) atau Kunjungi rumahnya. Notifikasi saat teman online.
   Daftar di server (GET/POST /api/teman); status online dari multiplayer. */
import { sesi } from "./ui.js";
import { daftarTab, esc, segarkanBilaTerbuka, toast } from "./dompet.js";
import { pemainOnline } from "./jaringan.js";
import { fp, fokusKe, modeKamera } from "./kamera.js";
import { diInterior, rumahKlik } from "./rumah.js";
import { sedangNaik } from "./transportasi.js";

let daftar = null, pengikut = 0, dimuat = 0;
const hdr = () => ({ "Content-Type": "application/json", Authorization: "Bearer " + sesi.token });
async function muat() {
  if (!sesi.token) return;
  try { const r = await fetch("/api/teman", { headers: hdr() }); if (r.ok) { const j = await r.json(); daftar = j.teman || []; pengikut = j.pengikut || 0; dimuat = Date.now(); segarkanBilaTerbuka(); } } catch (e) { /* luring */ }
}
async function ubah(u, tambah) {
  try {
    const r = await fetch("/api/teman", { method: "POST", headers: hdr(), body: JSON.stringify({ u, tambah }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || "Gagal");
    toast(tambah ? "@" + j.u + " ditambahkan ke teman" : "@" + j.u + " dihapus dari teman");
    await muat();
  } catch (e) { toast(e.message); }
}
const temanku = (u) => !!(daftar && daftar.some((t) => t.u === u));

/* Keterangan posisi teman yang online. */
function keadaan(p) {
  if (!p) return "offline";
  if (p.naik) return (p.naik.jenis === "bus" ? "naik bus Trans Merdu" : "naik KRL Merdu");
  if (p.pribadi) return "berkendara " + ({ sepeda: "sepeda", motor: "motor", mobil: "mobil" }[p.pribadi] || "");
  const d = Math.hypot(p.tx - fp.x, p.tz - fp.z);
  return "online · " + (d < 1000 ? Math.round(d) + " m" : (d / 1000).toFixed(1).replace(".", ",") + " km") + " darimu";
}
const jalanKaki = () => (modeKamera === "orang" || modeKamera === "ketiga") && !diInterior && !sedangNaik();
function datangi(u) {
  const p = pemainOnline.get(u); if (!p) return;
  if (p.naik) { toast("@" + u + " sedang di dalam kendaraan — tunggu di halte/stasiun berikutnya"); return; }
  if (jalanKaki()) { fp.x = p.tx + 2.5; fp.z = p.tz + 2.5; fp.y = p.ty || 0; toast("Kamu tiba di dekat @" + u); }
  else fokusKe(p.tx, p.tz, 40);
  document.querySelector("#panel-dompet").hidden = true;
}
function kunjungiRumah(u) {
  const r = rumahKlik.find((x) => x.userData.pemilik && x.userData.pemilik.username === u);
  if (!r) { toast("Rumah @" + u + " belum termuat"); return; }
  const p = r.userData.pintu;
  if (jalanKaki()) { fp.x = p.x; fp.z = p.z + 3; fp.y = 0; fp.yaw = 0; toast("Di depan rumah @" + u + " — dekati pintu untuk bertamu"); }
  else fokusKe(p.x, p.z, 40);
  document.querySelector("#panel-dompet").hidden = true;
}

daftarTab("teman", (el) => {
  if (!sesi.saya) { el.innerHTML = '<div class="dompet-kosong">Masuk pakai Kartu Warga Negara dulu untuk berteman.</div>'; return; }
  if (!daftar || Date.now() - dimuat > 20000) muat();
  let h = '<form class="cari-teman"><input type="text" placeholder="Tambah teman: @username" maxlength="40" autocomplete="off"><button type="submit" class="dompet-tombol">Tambah</button></form>';
  if (!daftar) { el.innerHTML = h + '<div class="dompet-kosong">Memuat teman…</div>'; ikat(el); return; }
  const on = daftar.filter((t) => pemainOnline.has(t.u)), off = daftar.filter((t) => !pemainOnline.has(t.u));
  h += '<div class="dompet-judul">Temanku · ' + daftar.length + " (" + on.length + " online) · " + pengikut + " menambahkanmu</div>";
  if (!daftar.length) h += '<div class="dompet-kosong">Belum ada teman. Tambahkan dengan @username atau dari warga online di bawah.</div>';
  for (const t of on.concat(off)) {
    const p = pemainOnline.get(t.u);
    h += '<div class="baris-teman"><span class="titik-online' + (p ? " on" : "") + '"></span><span class="u-teman">@' + esc(t.u) + (t.saling ? ' <small class="saling">saling</small>' : "") +
      "<small>" + esc(keadaan(p)) + " · Rumah No. " + t.nomor_rumah + "</small></span>" +
      (p ? '<button type="button" class="dompet-tombol" data-datang="' + esc(t.u) + '">Datangi</button>' : "") +
      '<button type="button" class="dompet-tombol sekunder" data-rumah="' + esc(t.u) + '">Rumah</button>' +
      '<button type="button" class="hapus-teman" data-hapus="' + esc(t.u) + '" aria-label="Hapus teman">×</button></div>';
  }
  const dekat = [...pemainOnline.entries()].filter(([u]) => !temanku(u)).map(([u, p]) => [u, Math.hypot(p.tx - fp.x, p.tz - fp.z)]).sort((a, b) => a[1] - b[1]).slice(0, 6);
  if (dekat.length) {
    h += '<div class="dompet-judul">Warga online di dekatmu</div>';
    for (const [u, d] of dekat) h += '<div class="baris-teman"><span class="titik-online on"></span><span class="u-teman">@' + esc(u) + "<small>" + Math.round(d) + ' m</small></span><button type="button" class="dompet-tombol sekunder" data-tambah="' + esc(u) + '">Tambah</button></div>';
  }
  el.innerHTML = h; ikat(el);
});
function ikat(el) {
  const f = el.querySelector(".cari-teman");
  f.addEventListener("submit", (e) => { e.preventDefault(); const v = f.querySelector("input").value.trim(); if (v) ubah(v, true); });
  el.querySelectorAll("[data-tambah]").forEach((b) => b.addEventListener("click", () => { b.disabled = true; ubah(b.dataset.tambah, true); }));
  el.querySelectorAll("[data-hapus]").forEach((b) => b.addEventListener("click", () => ubah(b.dataset.hapus, false)));
  el.querySelectorAll("[data-datang]").forEach((b) => b.addEventListener("click", () => datangi(b.dataset.datang)));
  el.querySelectorAll("[data-rumah]").forEach((b) => b.addEventListener("click", () => kunjungiRumah(b.dataset.rumah)));
}

/* notifikasi teman online */
let onlineLalu = null;
setInterval(() => {
  if (!sesi.saya) return;
  if (!daftar) { if (Date.now() - dimuat > 60000) muat(); return; }
  const kini = new Set(daftar.filter((t) => pemainOnline.has(t.u)).map((t) => t.u));
  if (onlineLalu) for (const u of kini) if (!onlineLalu.has(u)) toast("Temanmu @" + u + " baru online — Dompet → Teman untuk mendatangi", 4500);
  onlineLalu = kini;
}, 3000);

