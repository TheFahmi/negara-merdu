/* Negara Merdu — modul "acara" (29 Nov 2026).
   ACARA KOTA TERJADWAL menurut JAM NYATA WIB (jam bersama): semua warga
   yang online datang ke tempat yang sama pada waktu yang sama.
   - Daftar acara + status (LIVE / mulai dalam …) di Menu, tombol "Pergi".
   - Papan melayang di lokasi selama acara; kembang api di akhir konser.
   - Toast saat acara dimulai; hadir di lokasi -> lapor("acara") untuk misi. */
import { $, JALAN, PUSAT_X, PUSAT_Z, sudutBlok } from "./inti.js";
import { scene } from "./bersama.js";
import { tBersama } from "./jamBersama.js";
import { fp, fokusKe, modeKamera } from "./kamera.js";
import { lapor, toast } from "./dompet.js";
import { sedangNaik } from "./transportasi.js";
import { namaCuaca } from "./cuaca.js";
import { batalIngatkan, ingatkanNotifikasi, sudahDiingatkan, unduhKalender } from "./pengingat.js";
import { ikon } from "./ikon.js";

const EPOH = Date.UTC(2026, 10, 1); // sama dengan jamBersama.js
const blokTengah = (k, b) => { const s = sudutBlok(k, b); return { x: s.x + JALAN / 2, z: s.z + JALAN + 35 }; };
export const TEMPAT_ACARA = {
  panggung: { nama: "Panggung Rakyat, Plaza", x: PUSAT_X + 80, z: PUSAT_Z - 22 },
  plaza: { nama: "Plaza Istana", x: PUSAT_X + 30, z: PUSAT_Z + 30 },
  pasar: { nama: "Pasar Desa", ...blokTengah(28, 28) },
  lapangan: { nama: "Lapangan Bola", ...blokTengah(20, 36) },
};
/* hari: 0 Minggu … 6 Sabtu (WIB); null = setiap hari. mulai/selesai jam desimal. */
const ACARA = [
  { id: "senam", nama: "Senam Pagi Bersama", hari: [0], mulai: 6, selesai: 8, tempat: "plaza" },
  { id: "upacara", nama: "Upacara Bendera", hari: [1], mulai: 7, selesai: 7.75, tempat: "plaza" },
  { id: "hutri", nama: "Upacara HUT RI", tgl: "08-17", mulai: 8, selesai: 9.5, tempat: "plaza" },
  { id: "pasarmalam", nama: "Pasar Malam", hari: [5, 6], mulai: 18, selesai: 23, tempat: "pasar" },
  { id: "konser", nama: "Konser Rakyat", hari: null, mulai: 19, selesai: 21, tempat: "panggung", kembangApi: true },
  { id: "nobar", nama: "Nonton Bareng Layar Tancap", hari: [6], mulai: 20, selesai: 22, tempat: "lapangan" },
];

/* Waktu WIB dari jam bersama (detik sejak EPOH). */
function wibKini() { return new Date(EPOH + tBersama() * 1000 + 7 * 3600e3); }
/* Kejadian acara a pada hari kalender WIB (Date di zona "UTC" = WIB). Kembalikan {mulai, selesai} ms WIB-UTC atau null. */
function padaHari(a, d) {
  if (a.tgl && (String(d.getUTCMonth() + 1).padStart(2, "0") + "-" + String(d.getUTCDate()).padStart(2, "0")) !== a.tgl) return null;
  if (!a.tgl && a.hari && !a.hari.includes(d.getUTCDay())) return null;
  const nol = Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
  return { mulai: nol + a.mulai * 3600e3, selesai: nol + a.selesai * 3600e3 };
}
/* Status semua acara: berlangsung / berikutnya (dalam 7 hari). */
export function statusAcara() {
  const kini = wibKini(), ms = kini.getTime(), hasil = [];
  for (const a of ACARA) {
    let k = null;
    for (let i = -1; i < 400 && !k; i++) { // acara tahunan (HUT RI) bisa jauh
      const w = padaHari(a, new Date(ms + i * 86400e3));
      if (w && w.selesai > ms) k = w;
    }
    if (!k) continue;
    hasil.push({ a, ...k, live: k.mulai <= ms && ms < k.selesai, sisa: (k.mulai - ms) / 1000, sisaSelesai: (k.selesai - ms) / 1000 });
  }
  return hasil.sort((x, y) => (y.live - x.live) || x.sisa - y.sisa);
}
function fmtSisa(d) {
  if (d < 3600) return Math.ceil(d / 60) + " mnt";
  if (d < 86400) return Math.floor(d / 3600) + " jam " + Math.floor((d % 3600) / 60) + " mnt";
  return Math.floor(d / 86400) + " hari";
}
const jamTeks = (j) => String(Math.floor(j)).padStart(2, "0") + ":" + String(Math.round((j % 1) * 60)).padStart(2, "0");

/* ---------- papan melayang di lokasi acara ---------- */
const PAPAN = new Map();
function papan(id, teks) {
  let p = PAPAN.get(id);
  if (!p) {
    const cv = document.createElement("canvas"); cv.width = 512; cv.height = 128;
    const tex = new THREE.CanvasTexture(cv), sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthWrite: false }));
    sp.scale.set(16, 4, 1); scene.add(sp); p = { cv, tex, sp, teks: "" }; PAPAN.set(id, p);
  }
  if (p.teks !== teks) {
    p.teks = teks; const c = p.cv.getContext("2d");
    c.clearRect(0, 0, 512, 128);
    c.fillStyle = "rgba(200,16,46,.92)"; c.beginPath(); if (c.roundRect) c.roundRect(6, 10, 500, 108, 26); else c.rect(6, 10, 500, 108); c.fill();
    c.fillStyle = "#fff"; c.textAlign = "center"; c.textBaseline = "middle";
    c.font = "bold 44px system-ui, sans-serif"; c.fillText(teks, 256, 52, 470);
    c.font = "bold 24px system-ui, sans-serif"; c.fillText("SEDANG BERLANGSUNG · ayo datang!", 256, 94, 470);
    p.tex.needsUpdate = true;
  }
  return p;
}

/* ---------- kembang api (deterministik dari jam bersama) ---------- */
const NP = 900, posK = new Float32Array(NP * 3), warnaK = new Float32Array(NP * 3);
const geoK = new THREE.BufferGeometry();
geoK.setAttribute("position", new THREE.BufferAttribute(posK, 3)); geoK.setAttribute("color", new THREE.BufferAttribute(warnaK, 3));
const matK = new THREE.PointsMaterial({ size: 1.6, vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
const kembang = new THREE.Points(geoK, matK); kembang.frustumCulled = false; kembang.visible = false; scene.add(kembang);
const WARNA = [[1, 0.3, 0.3], [1, 0.85, 0.3], [0.4, 0.8, 1], [0.6, 1, 0.5], [1, 0.5, 1]];
function acak(n) { let h = Math.imul(n ^ 0x27d4eb2d, 0x165667b1); h ^= h >>> 15; h = Math.imul(h, 0x85ebca77); h ^= h >>> 13; return (h >>> 0) / 4294967296; }
function gambarKembangApi(t, x0, z0) {
  const SEL = 1.3, PER = 30, n0 = Math.floor(t / SEL); let i = 0;
  for (let n = n0 - 3; n <= n0 && i < NP; n++) {
    const umur = t - n * SEL; if (umur < 0 || umur > 3.6) continue;
    const bx = x0 + (acak(n) - 0.5) * 90, bz = z0 + (acak(n + 7) - 0.5) * 60, by = 70 + acak(n + 3) * 40;
    const w = WARNA[Math.floor(acak(n + 11) * WARNA.length)], redup = Math.max(0, 1 - umur / 3.6);
    for (let k = 0; k < PER * 7 && i < NP; k++, i++) {
      const u = acak(n * 977 + k) * Math.PI * 2, v = Math.acos(2 * acak(n * 613 + k) - 1), r = 18 * (1 - Math.exp(-umur * 1.6));
      posK[i * 3] = bx + r * Math.sin(v) * Math.cos(u); posK[i * 3 + 1] = by + r * Math.cos(v) - 4 * umur * umur; posK[i * 3 + 2] = bz + r * Math.sin(v) * Math.sin(u);
      warnaK[i * 3] = w[0] * redup; warnaK[i * 3 + 1] = w[1] * redup; warnaK[i * 3 + 2] = w[2] * redup;
    }
  }
  for (; i < NP; i++) { posK[i * 3 + 1] = -999; }
  geoK.attributes.position.needsUpdate = true; geoK.attributes.color.needsUpdate = true;
}

/* ---------- loop ---------- */
let liveLalu = new Set(), tCek = 0;
const hadirSudah = new Set();
export function perbaruiAcara() {
  const st = statusAcara(), live = new Set();
  let api = null;
  for (const s of st) {
    const T = TEMPAT_ACARA[s.a.tempat], p = PAPAN.get(s.a.id);
    if (!s.live) { if (p) p.sp.visible = false; continue; }
    live.add(s.a.id);
    const pp = papan(s.a.id, s.a.nama); pp.sp.visible = true; pp.sp.position.set(T.x, 18, T.z);
    if (!liveLalu.has(s.a.id)) toast(s.a.nama + (tCek > 0 ? " dimulai" : " sedang berlangsung") + " di " + T.nama + "! Buka Menu untuk ke sana", 5000);
    if (s.a.kembangApi && s.sisaSelesai < 600) api = T;
    const kunci = s.a.id + "@" + s.mulai;
    if (!hadirSudah.has(kunci) && !sedangNaik() && (modeKamera === "orang" || modeKamera === "ketiga") && Math.hypot(fp.x - T.x, fp.z - T.z) < 70) {
      hadirSudah.add(kunci); lapor("acara", { id: s.a.id }); toast("Kamu ikut " + s.a.nama + "!");
    }
  }
  liveLalu = live; tCek++;
  apiAktif = api; kembang.visible = !!api;
}
let apiAktif = null;
(function loopApi() { if (apiAktif) gambarKembangApi(tBersama(), apiAktif.x, apiAktif.z); requestAnimationFrame(loopApi); })();

/* ---------- daftar di Menu ---------- */
function pergi(id) {
  const a = ACARA.find((x) => x.id === id), T = a && TEMPAT_ACARA[a.tempat]; if (!T) return;
  if ((modeKamera === "orang" || modeKamera === "ketiga") && !sedangNaik()) { fp.x = T.x - 12; fp.z = T.z + 10; fp.y = 0; toast("Menuju " + T.nama); }
  else fokusKe(T.x, T.z, 90);
  $("#panel-menu").hidden = true;
}
function gambarDaftar() {
  const el = $("#daftar-acara"); if (!el || $("#panel-menu").hidden) return;
  $("#info-cuaca").textContent = "Cuaca sekarang: " + namaCuaca() + " · sama untuk semua warga";
  const st = statusAcara().slice(0, 5);
  el.innerHTML = st.map((s) => {
    const T = TEMPAT_ACARA[s.a.tempat];
    const ket = s.live ? "sampai " + jamTeks(s.a.selesai) + " WIB · " + T.nama : "mulai dalam " + fmtSisa(s.sisa) + " · " + jamTeks(s.a.mulai) + " WIB · " + T.nama;
    const kunci = s.a.id + "-" + s.mulai, ingat = sudahDiingatkan(kunci);
    const tombolIngat = s.live ? "" : '<button type="button" class="ingat' + (ingat ? " aktif" : "") + '" data-ingat="' + s.a.id + '" data-mulai="' + s.mulai + '" aria-label="Ingatkan">' + ikon("lonceng", 16) + "</button>";
    return '<div class="acara' + (s.live ? " berlangsung" : "") + '"><div><b>' + s.a.nama + "</b><small>" + ket + "</small>" +
      '<div class="ingat-pilih" hidden data-untuk="' + kunci + '"><button type="button" data-cara="notif">' + (ingat ? "Batalkan pengingat" : "Ingatkan 10 menit sebelum") + '</button><button type="button" data-cara="ics">Tambah ke kalender HP</button></div></div>' +
      tombolIngat + '<button type="button" data-pergi="' + s.a.id + '">Pergi</button></div>';
  }).join("");
  el.querySelectorAll("[data-pergi]").forEach((b) => b.addEventListener("click", () => pergi(b.dataset.pergi)));
  el.querySelectorAll("[data-ingat]").forEach((b) => b.addEventListener("click", () => {
    const pilih = b.parentElement.querySelector(".ingat-pilih"); pilih.hidden = !pilih.hidden;
  }));
  el.querySelectorAll(".ingat-pilih button").forEach((b) => b.addEventListener("click", () => {
    const kotak = b.parentElement, baris = kotak.closest(".acara"), tb = baris.querySelector("[data-ingat]");
    const s = statusAcara().find((x) => x.a.id === tb.dataset.ingat && String(x.mulai) === tb.dataset.mulai); if (!s) return;
    const kunci = kotak.dataset.untuk, T = TEMPAT_ACARA[s.a.tempat], UTC = (ms) => ms - 7 * 3600e3; // s.mulai = jam dinding WIB dalam ms "UTC"
    if (b.dataset.cara === "ics") unduhKalender(kunci, s.a.nama, T.nama, UTC(s.mulai), UTC(s.selesai));
    else if (sudahDiingatkan(kunci)) batalIngatkan(kunci);
    else ingatkanNotifikasi(kunci, s.a.nama, T.nama, UTC(s.mulai));
    kotak.hidden = true; gambarDaftar();
  }));
}
$("#tombol-menu").addEventListener("click", () => setTimeout(gambarDaftar, 0));
setInterval(gambarDaftar, 20000);
setInterval(perbaruiAcara, 1000);
