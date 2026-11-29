/* Negara Merdu — modul "galeri" (29 Nov 2026).
   GALERI KOTA: foto jepretan warga (tombol kamera) bisa dikirim ke galeri.
   Setelah disetujui Pak Presiden (admin) foto tampil bergiliran di papan
   galeri besar di plaza (ganti tiap 8 detik) dan di Menu -> Galeri kota.
   Foto diperkecil (maks lebar 1280 px, JPEG <= 380 KB) sebelum dikirim. */
import { $, PUSAT_X, PUSAT_Z } from "./inti.js";
import { scene } from "./bersama.js";
import { sesi } from "./ui.js";
import { lapor, toast } from "./dompet.js";

/* ---------- kirim dari layar foto ---------- */
const aksi = $("#foto-aksi");
const tombolKirim = document.createElement("button"); tombolKirim.type = "button"; tombolKirim.id = "foto-galeri"; tombolKirim.textContent = "Kirim ke Galeri";
if (aksi) aksi.prepend(tombolKirim);
setInterval(() => { tombolKirim.hidden = !sesi.token; }, 1000);
async function perkecil(src) {
  const img = await new Promise((ok, gagal) => { const i = new Image(); i.onload = () => ok(i); i.onerror = gagal; i.src = src; });
  const k = Math.min(1, 1280 / img.naturalWidth), cv = document.createElement("canvas");
  cv.width = Math.round(img.naturalWidth * k); cv.height = Math.round(img.naturalHeight * k);
  cv.getContext("2d").drawImage(img, 0, 0, cv.width, cv.height);
  for (const q of [0.82, 0.72, 0.6, 0.5]) {
    const b = await new Promise((ok) => cv.toBlob(ok, "image/jpeg", q));
    if (b && b.size <= 380000) return b;
  }
  return null;
}
tombolKirim.addEventListener("click", async () => {
  const src = $("#foto-hasil").src; if (!src || !sesi.token) return;
  tombolKirim.disabled = true; tombolKirim.textContent = "Mengirim…";
  try {
    const b = await perkecil(src); if (!b) throw new Error("Foto terlalu besar");
    const r = await fetch("/api/galeri", { method: "POST", headers: { "Content-Type": "image/jpeg", Authorization: "Bearer " + sesi.token }, body: b });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || "Gagal mengirim");
    toast("Foto terkirim ke Galeri Kota — tampil setelah disetujui Pak Presiden", 4500);
    lapor("galeri", {});
    tombolKirim.textContent = "Terkirim";
    return;
  } catch (e) { toast(e.message); }
  tombolKirim.disabled = false; tombolKirim.textContent = "Kirim ke Galeri";
});
// tombol kirim aktif lagi untuk foto berikutnya
new MutationObserver(() => { tombolKirim.disabled = false; tombolKirim.textContent = "Kirim ke Galeri"; }).observe($("#foto-hasil"), { attributes: true, attributeFilter: ["src"] });

/* ---------- papan galeri di plaza ---------- */
const BINGKAI = 0x7a4a21, W = 12, H = 7.2;
const papan = new THREE.Group();
papan.position.set(PUSAT_X + 25, 0, PUSAT_Z + 40); papan.rotation.y = 0; // sisi selatan plaza (antara taman bunga & kaki lima), menghadap selatan — tidak menghalangi panggung
const kayu = new THREE.MeshStandardMaterial({ color: BINGKAI, roughness: 0.8 });
for (const x of [-W / 2 + 0.3, W / 2 - 0.3]) { const t = new THREE.Mesh(new THREE.BoxGeometry(0.4, 3.2, 0.4), kayu); t.position.set(x, 1.6, 0); papan.add(t); }
const rangka = new THREE.Mesh(new THREE.BoxGeometry(W + 0.5, H + 0.5, 0.3), kayu); rangka.position.set(0, 3.2 + H / 2, 0); papan.add(rangka);
const matFoto = new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }); // foto apa adanya (tanpa tone mapping / pucat)
const layar = new THREE.Mesh(new THREE.PlaneGeometry(W, H), matFoto); layar.position.set(0, 3.2 + H / 2, 0.16); papan.add(layar);
const cvJudul = document.createElement("canvas"); cvJudul.width = 1024; cvJudul.height = 96;
const texJudul = new THREE.CanvasTexture(cvJudul);
const judul = new THREE.Mesh(new THREE.PlaneGeometry(W + 0.5, (W + 0.5) * 96 / 1024), new THREE.MeshBasicMaterial({ map: texJudul, transparent: true }));
judul.position.set(0, 3.2 + H + 0.25 + (W + 0.5) * 48 / 1024, 0.16); papan.add(judul);
papan.traverse((o) => { if (o.isMesh) o.castShadow = true; });
scene.add(papan);
function tulisJudul(teks) {
  const c = cvJudul.getContext("2d"); c.clearRect(0, 0, 1024, 96);
  c.fillStyle = "#2e9e5b"; c.beginPath(); if (c.roundRect) c.roundRect(0, 6, 1024, 84, 20); else c.rect(0, 6, 1024, 84); c.fill();
  c.fillStyle = "#fff"; c.font = "bold 44px system-ui, sans-serif"; c.textAlign = "center"; c.textBaseline = "middle"; c.fillText(teks, 512, 50, 980);
  texJudul.needsUpdate = true;
}
function teksturKosong() {
  const cv = document.createElement("canvas"); cv.width = 640; cv.height = 384; const c = cv.getContext("2d");
  c.fillStyle = "#fffbf0"; c.fillRect(0, 0, 640, 384); c.fillStyle = "#44584c"; c.textAlign = "center";
  c.font = "bold 34px system-ui, sans-serif"; c.fillText("Galeri Kota Negara Merdu", 320, 160);
  c.font = "24px system-ui, sans-serif"; c.fillText("Jepret dengan tombol kamera, lalu", 320, 215); c.fillText("tekan 'Kirim ke Galeri'", 320, 250);
  return new THREE.CanvasTexture(cv);
}
let foto = [], idx = 0, texKini = null;
const loader = new THREE.TextureLoader();
async function muatDaftar() {
  try { const r = await fetch("/api/galeri"); if (r.ok) foto = (await r.json()).foto || []; } catch (e) { /* luring */ }
  if (!foto.length) { matFoto.map = teksturKosong(); matFoto.needsUpdate = true; tulisJudul("GALERI KOTA · kirim fotomu!"); }
  gambarMenu();
}
function tampilBerikut() {
  if (!foto.length) return;
  const f = foto[idx++ % foto.length];
  loader.load("/api/galeri/gambar?id=" + f.id, (t) => {
    if (texKini) texKini.dispose();
    t.encoding = THREE.sRGBEncoding; texKini = t; matFoto.map = t; matFoto.needsUpdate = true;
    tulisJudul("GALERI KOTA · foto @" + f.u);
  });
}
muatDaftar().then(tampilBerikut);
setInterval(tampilBerikut, 8000);
setInterval(muatDaftar, 120000);

/* ---------- Menu -> Galeri kota ---------- */
function gambarMenu() {
  const el = $("#galeri-menu"); if (!el) return;
  if (!foto.length) { el.innerHTML = '<p class="galeri-kosong">Belum ada foto. Jepret dengan tombol kamera lalu Kirim ke Galeri.</p>'; return; }
  el.innerHTML = foto.slice(0, 12).map((f) => '<button type="button" data-foto="' + f.id + '"><img loading="lazy" alt="Foto @' + f.u + '" src="/api/galeri/gambar?id=' + f.id + '"><span>@' + f.u + "</span></button>").join("");
  el.querySelectorAll("[data-foto]").forEach((b) => b.addEventListener("click", () => {
    $("#foto-hasil").src = "/api/galeri/gambar?id=" + b.dataset.foto;
    $("#foto-simpan").href = $("#foto-hasil").src; $("#foto-bagikan").hidden = true; tombolKirim.hidden = true;
    $("#foto-overlay").hidden = false; $("#panel-menu").hidden = true;
  }));
}
