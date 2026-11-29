/* Negara Merdu — modul "emote" (29 Nov 2026).
   EMOTE / GESTUR: melambai, tepuk tangan, joget, hormat, lompat. Karakter
   sendiri (terlihat di 3rd Person) dan karakter pemain lain memainkannya;
   disiarkan lewat WebSocket {jenis:"emote", nama} (server meneruskan).
   Pose ditimpakan SESUDAH animasi jalan/hidup tiap frame (main.js memanggil
   perbaruiEmote setelah perbaruiPemainLain). Bergerak membatalkan emote. */
import { $ } from "./inti.js";
import { fp, karSaya, modeKamera } from "./kamera.js";
import { pemainOnline, ws } from "./jaringan.js";
import { sesi } from "./ui.js";
import { ikon } from "./ikon.js";
import { lapor } from "./dompet.js";

export const EMOTE = {
  lambai: { nama: "Lambai", lama: 3.2 },
  tepuk: { nama: "Tepuk tangan", lama: 3.2 },
  joget: { nama: "Joget", lama: 7 },
  hormat: { nama: "Hormat", lama: 3.5 },
  lompat: { nama: "Lompat", lama: 2.4 },
};
let milikku = null; // {nama, t0, x, z}

/* Timpa pose karakter kar untuk emote nama pada detik ke-e sejak mulai. */
function pose(kar, nama, e) {
  const u = kar.userData; if (!u.lenganK || !u.lenganR) return;
  const mulus = Math.min(1, e / 0.25); // masuk halus
  if (nama === "lambai") {
    u.lenganR.rotation.set(0, 0, mulus * (2.55 + Math.sin(e * 9) * 0.35));
    if (u.sikuR) u.sikuR.rotation.x = -0.2;
  } else if (nama === "tepuk") {
    const b = Math.abs(Math.sin(e * 7));
    u.lenganK.rotation.set(-1.25 * mulus, 0, -(0.1 + b * 0.35));
    u.lenganR.rotation.set(-1.25 * mulus, 0, 0.1 + b * 0.35);
    if (u.sikuK) u.sikuK.rotation.x = -0.6; if (u.sikuR) u.sikuR.rotation.x = -0.6;
  } else if (nama === "joget") {
    const a = Math.sin(e * 6);
    u.lenganK.rotation.set(0, 0, -mulus * (1.6 + a * 0.9));
    u.lenganR.rotation.set(0, 0, mulus * (1.6 - a * 0.9));
    if (u.tubuh) u.tubuh.rotation.y = a * 0.35;
    if (u.kakiK) { u.kakiK.rotation.x = Math.max(0, a) * -0.5; u.kakiR.rotation.x = Math.max(0, -a) * -0.5; }
  } else if (nama === "hormat") {
    u.lenganR.rotation.set(-0.35 * mulus, 0, 1.25 * mulus);
    if (u.sikuR) u.sikuR.rotation.x = -2.1 * mulus;
  } else if (nama === "lompat") {
    const h = Math.abs(Math.sin(e * Math.PI / 0.8)) * 0.9;
    kar.position.y += h;
    u.lenganK.rotation.set(0, 0, -2.4 * mulus); u.lenganR.rotation.set(0, 0, 2.4 * mulus);
  }
}
function lepas(kar) { // kembalikan bagian yang tidak disentuh animasi jalan
  const u = kar.userData;
  if (u.lenganK) { u.lenganK.rotation.z = 0; u.lenganR.rotation.z = 0; u.lenganK.rotation.y = 0; u.lenganR.rotation.y = 0; }
  if (u.sikuK) { u.sikuK.rotation.x = -0.14; u.sikuR.rotation.x = -0.14; }
  if (u.tubuh) u.tubuh.rotation.y = 0;
}

/* Dipanggil main.js tiap frame sesudah karakter diperbarui. */
export function perbaruiEmote() {
  const kini = performance.now() / 1000;
  if (milikku) {
    const e = kini - milikku.t0, gerak = Math.hypot(fp.x - milikku.x, fp.z - milikku.z) > 0.3;
    if (e > EMOTE[milikku.nama].lama || gerak) { if (karSaya) lepas(karSaya); milikku = null; }
    else if (karSaya && modeKamera === "ketiga") pose(karSaya, milikku.nama, e);
  }
  for (const p of pemainOnline.values()) {
    if (!p.emote || !p.grup) continue;
    const e = kini - p.emote.t0;
    if (e > EMOTE[p.emote.nama].lama) { lepas(p.grup); p.emote = null; continue; }
    pose(p.grup, p.emote.nama, e);
  }
}
/* Pesan WS {jenis:"emote", u, nama} (jaringan.js meneruskan ke sini). */
export function terimaEmote(m) {
  const p = pemainOnline.get(m.u); if (!p || !EMOTE[m.nama]) return;
  p.emote = { nama: m.nama, t0: performance.now() / 1000 };
}
function mainkan(nama) {
  milikku = { nama, t0: performance.now() / 1000, x: fp.x, z: fp.z };
  if (ws && ws.readyState === 1 && sesi.saya) { try { ws.send(JSON.stringify({ jenis: "emote", nama })); } catch (e) { /* abaikan */ } }
  lapor("emote", { nama });
}

/* ---------- tombol & pilihan ---------- */
const bungkus = document.createElement("div"); bungkus.id = "emote"; bungkus.hidden = true;
bungkus.innerHTML = '<button type="button" class="emote-buka" aria-label="Gaya / emote">' + ikon("lambai", 24) + "</button>" +
  '<div class="emote-daftar" hidden>' + Object.entries(EMOTE).map(([k, v]) => '<button type="button" data-emote="' + k + '" aria-label="' + v.nama + '">' + ikon(k, 26) + "<span>" + v.nama + "</span></button>").join("") + "</div>";
($("#hud") || document.body).appendChild(bungkus);
const daftar = bungkus.querySelector(".emote-daftar");
bungkus.querySelector(".emote-buka").addEventListener("click", () => { daftar.hidden = !daftar.hidden; });
bungkus.querySelectorAll("[data-emote]").forEach((b) => b.addEventListener("click", () => {
  daftar.hidden = true;
  mainkan(b.dataset.emote);
}));
setInterval(() => { const ok = modeKamera === "ketiga" || modeKamera === "orang"; bungkus.hidden = !ok; if (!ok) daftar.hidden = true; }, 500);
