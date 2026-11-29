/* Negara Merdu — modul "kerja" (29 Nov 2026).
   PEKERJAAN WARGA: pilih satu profesi di Dompet Warga -> Kerja, selesaikan
   tugasnya, upah masuk ke saldo Kartu Merdu.
   - Kurir Pasar: ambil paket di Pasar Desa, antar ke rumah warga.
   - Petugas Kebersihan: pungut 6 kantong sampah di plaza.
   - Kondektur Trans Merdu: naik bus, upah tiap bus tiba di halte.
   - Pemandu Wisata: kunjungi 3 tempat penting berurutan.
   Tujuan ditandai tiang cahaya + panah; bar tugas di atas layar. */
import { $, JALAN, PUSAT_X, PUSAT_Z, sudutBlok } from "./inti.js";
import { scene } from "./bersama.js";
import { UPAH, aksiServer, bayarUpah, daftarTab, esc, lapor, modeServer, rupiah, segarkanBilaTerbuka, toast } from "./dompet.js";
import { sesi } from "./ui.js";
import { fp, modeKamera } from "./kamera.js";
import { KAIT_PERJALANAN, sedangNaik, titikTransportasi } from "./transportasi.js";
import { rumahKlik } from "./rumah.js";

const pasar = (() => { const s = sudutBlok(28, 28); return { nama: "Pasar Desa", x: s.x + JALAN / 2, z: s.z + JALAN + 35 }; })();
const PROFESI = {
  kurir: { nama: "Kurir Pasar", desk: "Ambil paket di Pasar Desa lalu antar ke rumah warga. Rp 5.000 per antaran, Rp 6.000 bila di bawah 3 menit." },
  bersih: { nama: "Petugas Kebersihan", desk: "Pungut 6 kantong sampah di sekitar plaza. Rp 500 per kantong, +Rp 2.000 bila semua terkumpul." },
  kondektur: { nama: "Kondektur Trans Merdu", desk: "Naik bus Trans Merdu dan layani penumpang: Rp 1.000 setiap bus tiba di halte (maks 10 halte per tugas)." },
  pemandu: { nama: "Pemandu Wisata", desk: "Antar rombongan ke 3 tempat penting berurutan. Rp 2.000 per tempat, +Rp 2.000 di akhir tur." },
};

/* ---------- penanda tujuan ---------- */
const matTiang = new THREE.MeshBasicMaterial({ color: 0xffc23d, transparent: true, opacity: 0.45, depthWrite: false, fog: false });
const tiang = new THREE.Mesh(new THREE.CylinderGeometry(1.2, 1.2, 60, 16, 1, true), matTiang);
const panah = new THREE.Mesh(new THREE.ConeGeometry(1.6, 3, 4), new THREE.MeshBasicMaterial({ color: 0xffc23d, fog: false }));
panah.rotation.x = Math.PI;
const penanda = new THREE.Group(); tiang.position.y = 30; penanda.add(tiang, panah); penanda.visible = false; scene.add(penanda);
const SAMPAH = [];
const geoSampah = new THREE.IcosahedronGeometry(0.55, 0), matSampah = new THREE.MeshStandardMaterial({ color: 0x24282c, roughness: 0.6, flatShading: true });

const tugas = { profesi: null, tahap: null, tujuan: null, mulai: 0, n: 0, daftar: null };
function tandai(t) { tugas.tujuan = t; penanda.visible = !!t; if (t) penanda.position.set(t.x, 0, t.z); }
function bar(teks) { const el = $("#tugas-kerja"); if (!el) return; el.hidden = !teks; if (teks) el.textContent = teks; }
const jalanKaki = () => (modeKamera === "orang" || modeKamera === "ketiga") && !sedangNaik();

function rumahAcak() {
  const kandidat = rumahKlik.filter((r) => r.userData.pintu && Math.hypot(r.userData.pintu.x - pasar.x, r.userData.pintu.z - pasar.z) < 700);
  const r = kandidat[Math.floor(Math.random() * kandidat.length)] || rumahKlik[0];
  return r ? { nama: "rumah @" + r.userData.pemilik.username, x: r.userData.pintu.x, z: r.userData.pintu.z } : null;
}
function mulai(id) {
  berhenti(true);
  tugas.profesi = id; tugas.mulai = performance.now(); tugas.n = 0;
  if (id === "kurir") { tugas.tahap = "ambil"; tandai(pasar); }
  else if (id === "bersih") {
    tugas.tahap = "pungut";
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2 + Math.random() * 0.6, r = 25 + Math.random() * 55;
      const m = new THREE.Mesh(geoSampah, matSampah); m.position.set(PUSAT_X + 30 + Math.cos(a) * r, 0.75, PUSAT_Z + 25 + Math.sin(a) * r); m.scale.set(1, 1.2, 1); m.castShadow = true;
      scene.add(m); SAMPAH.push(m);
    }
    tandai(SAMPAH[0].position);
  } else if (id === "kondektur") { tugas.tahap = "naik"; const h = titikTransportasi().hub; tandai(h); }
  else if (id === "pemandu") {
    const T = titikTransportasi();
    tugas.daftar = [T.stasiun[0], { nama: "Panggung Rakyat", x: PUSAT_X + 80, z: PUSAT_Z - 22 }, T.hub || pasar].filter(Boolean);
    tugas.tahap = "tur"; tandai(tugas.daftar[0]);
  }
  toast("Mulai bekerja sebagai " + PROFESI[id].nama);
  segarkanBilaTerbuka();
}
function berhenti(diam) {
  for (const m of SAMPAH) scene.remove(m); SAMPAH.length = 0;
  tugas.profesi = null; tugas.tahap = null; tandai(null); bar(null);
  if (!diam) { toast("Selesai bekerja"); segarkanBilaTerbuka(); }
}
/* upah: nominal ditentukan dompet (server bila masuk akun); jenis = kunci UPAH */
function upah(jenis, ket) { return bayarUpah(jenis, ket); }

KAIT_PERJALANAN.tiba = ({ jenis, nama }) => {
  if (tugas.profesi !== "kondektur" || jenis !== "bus") return;
  tugas.n++; upah("kondektur", nama).then((n) => { if (n) toast("Penumpang dilayani di " + nama + " · +" + rupiah(n)); });
  if (tugas.n >= 10) { toast("Tugas kondektur selesai (10 halte)"); berhenti(true); segarkanBilaTerbuka(); }
};

/* ---------- LOWONGAN DARI PEMERINTAH (dibayar Kas Pajak Warga) ---------- */
let lowongan = null, lowonganDimuat = 0, klaimJalan = false;
async function muatLowongan() {
  try {
    const r = await fetch("/api/lowongan", sesi.token ? { headers: { Authorization: "Bearer " + sesi.token } } : undefined);
    if (r.ok) { lowongan = (await r.json()).lowongan || []; lowonganDimuat = Date.now(); segarkanBilaTerbuka(); }
  } catch (e) { /* luring */ }
}
function mulaiLowongan(l) {
  berhenti(true);
  tugas.profesi = "lowongan"; tugas.lowongan = l; tugas.mulai = performance.now();
  tandai({ nama: l.tempat, x: l.x, z: l.z });
  toast("Lowongan diambil: " + l.judul + " — datang ke " + l.tempat);
}
async function klaimLowongan() {
  if (klaimJalan) return; klaimJalan = true;
  const l = tugas.lowongan;
  try {
    const j = await aksiServer({ jenis: "lowongan", id: l.id });
    toast("Tugas selesai: " + l.judul + " · +" + rupiah(j.n) + " dari Kas Pajak Warga", 4500);
    lapor("kerja", { n: j.n });
  } catch (e) { toast(e.message); }
  klaimJalan = false; lowongan = null; berhenti(true); segarkanBilaTerbuka();
}

/* ---------- loop tugas (5x/detik) ---------- */
setInterval(() => {
  if (!tugas.profesi) return;
  const t = tugas.tujuan, d = t ? Math.hypot(fp.x - t.x, fp.z - t.z) : 0;
  const jarak = t ? (d > 1000 ? (d / 1000).toFixed(1).replace(".", ",") + " km" : Math.round(d) + " m") : "";
  const P = tugas.profesi;
  if (P === "lowongan") {
    bar("Lowongan: " + tugas.lowongan.judul + " · menuju " + t.nama + " · " + jarak);
    if (jalanKaki() && d < 10) klaimLowongan();
    return;
  }
  if (P === "kurir") {
    bar((tugas.tahap === "ambil" ? "Ambil paket di Pasar Desa" : "Antar paket ke " + t.nama) + " · " + jarak);
    if (jalanKaki() && d < 6) {
      if (tugas.tahap === "ambil") { tugas.tahap = "antar"; tugas.mulai = performance.now(); tandai(rumahAcak()); toast("Paket diambil — antar ke " + tugas.tujuan.nama); }
      else {
        const cepat = (performance.now() - tugas.mulai) / 1000 < 180;
        upah(cepat ? "kurir_cepat" : "kurir", "ke " + t.nama).then((n) => { if (n) toast("Paket sampai! +" + rupiah(n) + (cepat ? " (bonus cepat)" : "") + " · ambil paket berikutnya di pasar"); });
        tugas.tahap = "ambil"; tandai(pasar);
      }
    }
  } else if (P === "bersih") {
    bar("Pungut sampah di plaza · " + SAMPAH.length + " tersisa · terdekat " + jarak);
    let dekat = null, dMin = Infinity;
    for (const m of SAMPAH) { const dd = Math.hypot(fp.x - m.position.x, fp.z - m.position.z); if (dd < dMin) { dMin = dd; dekat = m; } }
    if (dekat && jalanKaki() && dMin < 2.8) {
      scene.remove(dekat); SAMPAH.splice(SAMPAH.indexOf(dekat), 1); upah("sampah", "");
      if (!SAMPAH.length) { setTimeout(() => upah("bersih_bonus", ""), 2500); toast("Plaza bersih! Bonus segera masuk"); berhenti(true); segarkanBilaTerbuka(); return; }
      toast("Sampah dipungut · +" + rupiah(UPAH.sampah));
    }
    if (SAMPAH.length) { let n = SAMPAH[0], m0 = Infinity; for (const m of SAMPAH) { const dd = Math.hypot(fp.x - m.position.x, fp.z - m.position.z); if (dd < m0) { m0 = dd; n = m; } } tandai(n.position); }
  } else if (P === "kondektur") {
    if (sedangNaik()) { tandai(null); bar("Kondektur · " + tugas.n + "/10 halte · upah tiap bus tiba di halte"); }
    else { if (!tugas.tujuan) tandai(titikTransportasi().hub); bar("Naik bus Trans Merdu di halte mana saja (Hub ditandai) · " + jarak); }
  } else if (P === "pemandu") {
    bar("Tur " + (tugas.n + 1) + "/" + tugas.daftar.length + " · menuju " + t.nama + " · " + jarak);
    if (jalanKaki() && d < 12) {
      tugas.n++; upah("pemandu", t.nama);
      if (tugas.n >= tugas.daftar.length) { setTimeout(() => upah("pemandu_bonus", ""), 1500); toast("Tur selesai! Bonus segera masuk"); berhenti(true); segarkanBilaTerbuka(); return; }
      toast("Tiba di " + t.nama + " · +" + rupiah(UPAH.pemandu)); tandai(tugas.daftar[tugas.n]);
    }
  }
}, 200);
(function putar() { if (penanda.visible) { const t = performance.now() / 1000; panah.position.y = 9 + Math.sin(t * 3) * 0.8; panah.rotation.y = t * 1.5; matTiang.opacity = 0.32 + Math.sin(t * 4) * 0.1; } requestAnimationFrame(putar); })();

daftarTab("kerja", (el) => {
  let h = "";
  if (!lowongan || Date.now() - lowonganDimuat > 20000) muatLowongan();
  if (lowongan && lowongan.length) {
    h += '<div class="dompet-judul">Lowongan dari Pemerintah · dibayar Kas Pajak Warga</div>';
    for (const l of lowongan) {
      const penuh = l.terisi >= l.kuota, sedang = tugas.profesi === "lowongan" && tugas.lowongan && tugas.lowongan.id === l.id;
      const label = l.diambil ? "Sudah dikerjakan" : sedang ? "Sedang dikerjakan" : penuh ? "Kuota penuh" : !modeServer() ? "Masuk dulu" : "Ambil";
      h += '<div class="misi lowongan"><b>' + esc(l.judul) + "</b><p>" + esc(l.desk || "") + (l.desk ? " " : "") + "Lokasi: " + esc(l.tempat) + ".</p>" +
        '<div class="misi-kaki"><span>' + rupiah(l.upah) + " · sisa " + Math.max(0, l.kuota - l.terisi) + " dari " + l.kuota + " warga</span>" +
        '<button type="button" class="dompet-tombol" data-lowongan="' + l.id + '"' + (label === "Ambil" ? "" : " disabled") + ">" + label + "</button></div></div>";
    }
  }
  if (tugas.profesi === "lowongan") h += '<div class="misi selesai"><b>Sedang mengerjakan lowongan</b><p>' + esc(tugas.lowongan.judul) + '</p><button type="button" class="dompet-tombol sekunder" id="kerja-berhenti">Batalkan</button></div>';
  else if (tugas.profesi) h += '<div class="misi selesai"><b>Sedang bekerja: ' + PROFESI[tugas.profesi].nama + '</b><p>' + PROFESI[tugas.profesi].desk + '</p><button type="button" class="dompet-tombol sekunder" id="kerja-berhenti">Berhenti bekerja</button></div>';
  h += '<div class="dompet-judul">Pilih pekerjaan</div>';
  for (const [id, p] of Object.entries(PROFESI)) {
    if (id === tugas.profesi) continue;
    h += '<div class="misi"><b>' + p.nama + '</b><p>' + p.desk + '</p><button type="button" class="dompet-tombol" data-kerja="' + id + '">' + (tugas.profesi ? "Ganti ke sini" : "Mulai bekerja") + "</button></div>";
  }
  el.innerHTML = h;
  el.querySelectorAll("[data-kerja]").forEach((b) => b.addEventListener("click", () => { mulai(b.dataset.kerja); document.querySelector("#panel-dompet").hidden = true; }));
  el.querySelectorAll("[data-lowongan]").forEach((b) => b.addEventListener("click", () => { const l = lowongan.find((x) => String(x.id) === b.dataset.lowongan); if (l) { mulaiLowongan(l); document.querySelector("#panel-dompet").hidden = true; } }));
  const bh = el.querySelector("#kerja-berhenti"); if (bh) bh.addEventListener("click", () => berhenti(false));
});
