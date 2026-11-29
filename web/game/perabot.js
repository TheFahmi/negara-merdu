/* Negara Merdu — modul "perabot" (29 Nov 2026).
   PERABOT RUMAH: perabot yang dibeli di Merdu Mall ditata di 6 titik kosong
   interior rumah (ruangan template sudah berisi kasur, sofa, TV, dapur…).
   Tataan disimpan di server (POST /api/rumah-saya/perabot) dan dibaca saat
   siapa pun masuk rumah itu (GET /api/perabot?u=) — tamu melihat hal sama.
   Model prosedural low-poly senada dengan interior; perabot berdiri
   ditabrak (AABB), karpet & lukisan tidak. */
import { $ } from "./inti.js";
import { kotak } from "./bersama.js";
import { KAIT_INTERIOR, diInterior, interiorKonteks, grupInterior } from "./rumah.js";
import { sesi } from "./ui.js";
import { bukaDompet, esc, jumlahDiTas, segarkanBilaTerbuka, toast } from "./dompet.js";
import { KATALOG } from "./belanja.js";

/* Titik kosong (koordinat lokal ruangan, x -8..8 / z -6,5..6,5) — dipilih
   di luar AABB perabot bawaan bangunInterior (kasur, lemari, rak utara,
   sofa, TV, dapur, meja kerja, tanaman sudut, rak sepatu, lukisan & pigura
   dinding). yaw = arah muka perabot (lokal +z) ke dalam ruangan; dinding =
   jarak titik ke dinding di belakangnya untuk lukisan gantung (0 = kuda-kuda:
   dindingnya sudah berhias / ada jendela). */
export const SLOT = [
  { nama: "Dinding barat", x: -6.9, z: 0.5, yaw: Math.PI / 2, dinding: 0 },
  { nama: "Sudut barat daya", x: -5.8, z: 5.4, yaw: Math.PI, dinding: 1.1 },
  { nama: "Tengah barat", x: -3.0, z: 0.6, yaw: Math.PI / 2, dinding: 0 },
  { nama: "Dinding utara", x: -1.3, z: -5.5, yaw: 0, dinding: 1.0 },
  { nama: "Bawah jendela", x: 4.6, z: -5.4, yaw: 0, dinding: 0 },
  { nama: "Tengah timur", x: 2.6, z: -2.4, yaw: 0, dinding: 0 },
];
const PERABOT = KATALOG.filter((b) => b.kategori === "perabot");

/* ---------- model prosedural (muka ke +z, berdiri di y=0) ---------- */
function teksturLukisan() {
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 180;
  const c = cv.getContext("2d");
  const g = c.createLinearGradient(0, 0, 0, 180); g.addColorStop(0, "#9fd0ef"); g.addColorStop(1, "#f6e6c4"); c.fillStyle = g; c.fillRect(0, 0, 256, 180);
  c.fillStyle = "#f2c230"; c.beginPath(); c.arc(190, 50, 22, 0, Math.PI * 2); c.fill();
  c.fillStyle = "#6b8f71"; c.beginPath(); c.moveTo(0, 130); c.lineTo(70, 60); c.lineTo(140, 130); c.fill();
  c.fillStyle = "#4f7a5a"; c.beginPath(); c.moveTo(80, 135); c.lineTo(165, 70); c.lineTo(256, 135); c.fill();
  c.fillStyle = "#3fa565"; c.fillRect(0, 130, 256, 50);
  c.fillStyle = "#e8c268"; for (let i = 0; i < 9; i++) c.fillRect(10 + i * 28, 150 + (i % 2) * 6, 14, 4);
  return new THREE.CanvasTexture(cv);
}
let texLukisan = null;
function buatModel(id, aksen, slot) {
  const g = new THREE.Group(), K = (w, h, d, c, x, y, z) => { const m = kotak(w, h, d, c, x, y, z); m.castShadow = false; g.add(m); return m; };
  let tapak = null; // [setengah lebar x, setengah dalam z] lokal untuk tabrakan
  if (id === "tanaman") {
    const pot = new THREE.Mesh(new THREE.CylinderGeometry(0.34, 0.26, 0.6, 10), new THREE.MeshStandardMaterial({ color: 0xc8742c, roughness: 0.8 })); pot.position.y = 0.3; g.add(pot);
    const daun = new THREE.MeshStandardMaterial({ color: 0x3fa565, roughness: 0.7, flatShading: true });
    for (let i = 0; i < 5; i++) { const d = new THREE.Mesh(new THREE.IcosahedronGeometry(0.36 - i * 0.03, 0), daun); d.position.set(Math.cos(i * 1.3) * 0.18, 0.85 + i * 0.28, Math.sin(i * 1.3) * 0.18); g.add(d); }
    tapak = [0.4, 0.4];
  } else if (id === "lampu_hias") {
    K(0.5, 0.06, 0.5, 0x2f3a40, 0, 0.03, 0); K(0.06, 1.7, 0.06, 0x2f3a40, 0, 0.9, 0);
    const kap = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.38, 0.45, 12, 1, true), new THREE.MeshStandardMaterial({ color: 0xfff1cc, emissive: 0xffd27a, emissiveIntensity: 0.9, side: THREE.DoubleSide }));
    kap.position.y = 1.85; g.add(kap);
    tapak = [0.3, 0.3];
  } else if (id === "karpet") {
    K(2.6, 0.02, 1.8, new THREE.Color(aksen).multiplyScalar(0.6).getHex(), 0, 0.012, 0.4);
    K(2.3, 0.025, 1.5, 0xb5533c, 0, 0.02, 0.4); K(1.0, 0.03, 0.6, 0xf2c230, 0, 0.03, 0.4);
  } else if (id === "lukisan") {
    if (!texLukisan) texLukisan = teksturLukisan();
    const zDinding = slot.dinding ? -slot.dinding + 0.06 : 0;
    if (!slot.dinding) { K(0.06, 1.9, 0.06, 0x7a4a21, -0.45, 0.95, -0.2); K(0.06, 1.9, 0.06, 0x7a4a21, 0.45, 0.95, -0.2); K(0.06, 1.7, 0.06, 0x7a4a21, 0, 0.85, -0.55); tapak = [0.5, 0.4]; } // kuda-kuda
    K(1.5, 1.1, 0.06, 0x7a4a21, 0, slot.dinding ? 2.5 : 1.55, zDinding);
    const kanvas = new THREE.Mesh(new THREE.PlaneGeometry(1.32, 0.92), new THREE.MeshStandardMaterial({ map: texLukisan, roughness: 0.9 }));
    kanvas.position.set(0, slot.dinding ? 2.5 : 1.55, zDinding + 0.035); g.add(kanvas);
  } else if (id === "rak_buku") {
    K(1.6, 2.2, 0.08, 0x8a5a30, 0, 1.1, -0.2); K(0.08, 2.2, 0.45, 0x8a5a30, -0.78, 1.1, 0); K(0.08, 2.2, 0.45, 0x8a5a30, 0.78, 1.1, 0);
    const WB = [0xc8102e, 0x1d5a8f, 0x2e9e5b, 0xf2c230, 0x7b2ff7, 0xe8943a];
    for (let t = 0; t < 4; t++) {
      K(1.5, 0.05, 0.42, 0x8a5a30, 0, 0.1 + t * 0.55, 0);
      for (let i = 0; i < 9; i++) K(0.12, 0.34 + ((i * 7 + t) % 3) * 0.05, 0.3, WB[(i + t * 2) % WB.length], -0.62 + i * 0.155, 0.32 + t * 0.55, 0);
    }
    tapak = [0.85, 0.3];
  } else if (id === "meja_makan") {
    K(1.8, 0.08, 1.0, 0x8a5a30, 0, 0.78, 0);
    for (const [x, z] of [[-0.8, -0.42], [0.8, -0.42], [-0.8, 0.42], [0.8, 0.42]]) K(0.08, 0.76, 0.08, 0x6b4426, x, 0.38, z);
    for (const [x, z] of [[-0.5, 0.85], [0.5, 0.85], [-0.5, -0.85], [0.5, -0.85]]) { K(0.4, 0.06, 0.4, 0x9c6a38, x, 0.45, z); K(0.36, 0.44, 0.36, 0x7a4a21, x, 0.22, z); }
    for (const x of [-0.45, 0.45]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.16, 0.03, 14), new THREE.MeshStandardMaterial({ color: 0xffffff })); p.position.set(x, 0.835, 0); g.add(p); }
    tapak = [1.0, 1.1];
  } else if (id === "sofa") {
    const kain = 0x9c7a5b;
    K(2.1, 0.45, 0.9, kain, 0, 0.23, 0); K(2.1, 0.85, 0.26, kain, 0, 0.68, -0.33);
    for (const x of [-1.0, 1.0]) K(0.22, 0.65, 0.9, kain, x, 0.45, 0);
    for (const x of [-0.45, 0.45]) K(0.86, 0.14, 0.7, aksen, x, 0.52, 0.06);
    tapak = [1.12, 0.48];
  } else if (id === "tv") {
    K(1.8, 0.55, 0.45, 0x6b4426, 0, 0.28, 0);
    K(1.7, 0.98, 0.06, 0x15181b, 0, 1.15, -0.05);
    const layar = new THREE.Mesh(new THREE.PlaneGeometry(1.58, 0.86), new THREE.MeshStandardMaterial({ color: 0x2b4a6f, emissive: 0x3d78b8, emissiveIntensity: 0.8 }));
    layar.position.set(0, 1.15, -0.015); g.add(layar);
    tapak = [0.95, 0.3];
  }
  g.position.set(slot.x, 0, slot.z); g.rotation.y = slot.yaw;
  return { g, tapak };
}

/* ---------- pasang ke interior ---------- */
const cache = new Map(); // username -> {slot: barang}
let grupPerabot = null, kontekAktif = null;
async function ambilTataan(u, segar) {
  if (!segar && cache.has(u)) return cache.get(u);
  try { const r = await fetch("/api/perabot?u=" + encodeURIComponent(u)); if (r.ok) { const j = await r.json(); cache.set(u, j.slot || {}); return cache.get(u); } } catch (e) { /* luring */ }
  return cache.get(u) || {};
}
function pasang(g, w, halang, tataan) {
  if (grupPerabot && grupPerabot.parent) grupPerabot.parent.remove(grupPerabot);
  grupPerabot = new THREE.Group(); g.add(grupPerabot);
  const aksen = new THREE.Color(w.warna_baju || "#2e9e5b").getHex();
  for (const [i, id] of Object.entries(tataan)) {
    const slot = SLOT[+i]; if (!slot || !id) continue;
    const { g: m, tapak } = buatModel(id, aksen, slot);
    grupPerabot.add(m);
    if (tapak && halang) { // AABB dunia-lokal dari tapak yang diputar
      const c = Math.abs(Math.cos(slot.yaw)), s = Math.abs(Math.sin(slot.yaw));
      const hx = tapak[0] * c + tapak[1] * s, hz = tapak[0] * s + tapak[1] * c;
      halang(slot.x - hx, slot.x + hx, slot.z - hz, slot.z + hz);
    }
  }
}
KAIT_INTERIOR.tambah = (g, w, halang) => {
  if (!w || !w.username) return;
  kontekAktif = { g, w, halang };
  ambilTataan(w.username).then((t) => { if (kontekAktif && kontekAktif.g === g) pasang(g, w, halang, t); });
};

/* ---------- tata perabot (pemilik) ---------- */
const diRumahSendiri = () => diInterior && interiorKonteks && interiorKonteks.pemilik && sesi.saya && interiorKonteks.pemilik.username === sesi.saya.username;
const tombol = document.createElement("button");
tombol.id = "tombol-tata"; tombol.type = "button"; tombol.hidden = true; tombol.textContent = "Tata perabot";
($("#hud") || document.body).appendChild(tombol);
tombol.addEventListener("click", () => bukaDompet("rumah"));
setInterval(() => { tombol.hidden = !diRumahSendiri(); }, 600);

async function tata(slot, barang) {
  try {
    const r = await fetch("/api/rumah-saya/perabot", { method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + sesi.token }, body: JSON.stringify({ slot, barang }) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.error || "Gagal menyimpan");
    const t = Object.assign({}, cache.get(sesi.saya.username) || {}); if (barang) t[slot] = barang; else delete t[slot];
    cache.set(sesi.saya.username, t);
    if (diRumahSendiri() && kontekAktif && grupInterior === kontekAktif.g) pasang(kontekAktif.g, kontekAktif.w, null, t); // tabrakan baru berlaku saat masuk lagi
    toast(barang ? "Perabot ditata di " + SLOT[slot].nama : "Titik " + SLOT[slot].nama + " dikosongkan");
  } catch (e) { toast(e.message); }
  segarkanBilaTerbuka();
}

/* Bagian "Perabot di rumah" untuk tab Rumah (dipanggil rumahSaya.js). */
export function htmlPerabot() {
  if (!sesi.saya) return "";
  const t = cache.get(sesi.saya.username);
  if (!t) { ambilTataan(sesi.saya.username).then(segarkanBilaTerbuka); return '<div class="dompet-judul">Perabot di rumah</div><div class="dompet-kosong">Memuat…</div>'; }
  const dipakai = (id, kecuali) => Object.entries(t).filter(([i, b]) => b === id && +i !== kecuali).length;
  let h = '<div class="dompet-judul">Perabot di rumah</div>';
  const punya = PERABOT.filter((b) => jumlahDiTas(b.id) > 0);
  if (!punya.length) h += '<div class="dompet-kosong">Belum punya perabot. Beli di Merdu Mall (tanaman, lampu, karpet, lukisan, rak buku, meja makan, sofa, TV), lalu tata di sini.</div>';
  SLOT.forEach((s, i) => {
    const kini = t[i] || "";
    let opsi = '<option value="">— kosong —</option>';
    for (const b of punya) {
      const sisa = jumlahDiTas(b.id) - dipakai(b.id, i);
      if (sisa > 0 || kini === b.id) opsi += '<option value="' + b.id + '"' + (kini === b.id ? " selected" : "") + ">" + esc(b.nama) + "</option>";
    }
    h += '<div class="toko-baris"><span>' + esc(s.nama) + "</span><select class=\"pilih-perabot\" data-slot=\"" + i + "\"" + (punya.length ? "" : " disabled") + ">" + opsi + "</select></div>";
  });
  if (!diRumahSendiri()) h += '<div class="dompet-kosong">Masuk ke rumahmu untuk melihat hasil tataannya.</div>';
  return h;
}
export function ikatPerabot(el) {
  el.querySelectorAll(".pilih-perabot").forEach((s) => s.addEventListener("change", () => { s.disabled = true; tata(+s.dataset.slot, s.value); }));
}
