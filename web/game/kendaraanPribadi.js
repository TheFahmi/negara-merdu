/* Negara Merdu — modul "kendaraanPribadi" (29 Nov 2026).
   KENDARAAN PRIBADI: sepeda, motor atau mobil yang dibeli di Merdu Mall bisa
   dikendarai sendiri (tombol "Kendarai" di mode 1st/3rd Person, di luar
   ruangan). Laju jalan dikali (sepeda 1,6x, motor 2,3x, mobil 2,8x) memakai
   tabrakan yang sama dengan berjalan. Di 3rd Person karakter duduk di sadel
   (mobil: karakter di dalam, tersembunyi). Pemain lain melihat kendaraannya:
   posisi menyiarkan naik = "pribadi:<jenis>" (jaringan.js). */
import { $, SKALA_KARAKTER } from "./inti.js";
import { scene } from "./bersama.js";
import { LAJU, POSE, fp, modeKamera, tp } from "./kamera.js";
import { diInterior } from "./rumah.js";
import { sedangNaik } from "./transportasi.js";
import { jumlahDiTas, toast } from "./dompet.js";
import { klonKendaraanGLB } from "./aset3d.js";
import { ikon } from "./ikon.js";

export const JENIS = {
  sepeda: { nama: "Sepeda", laju: 1.6, duduk: 0.55, sembunyi: false },
  motor: { nama: "Motor", laju: 2.3, duduk: 0.5, sembunyi: false },
  mobil: { nama: "Mobil", laju: 2.8, duduk: 0, sembunyi: true },
};
const URUT = ["mobil", "motor", "sepeda"];
let aktif = null, model = null;

/* ---------- model ---------- */
function sepedaProsedural(warna) {
  const g = new THREE.Group();
  const besi = new THREE.MeshStandardMaterial({ color: warna, roughness: 0.4, metalness: 0.4 });
  const ban = new THREE.MeshStandardMaterial({ color: 0x1d1f22, roughness: 0.9 });
  for (const z of [-0.62, 0.62]) { const r = new THREE.Mesh(new THREE.TorusGeometry(0.42, 0.055, 8, 22), ban); r.rotation.y = Math.PI / 2; r.position.set(0, 0.47, z); g.add(r); }
  const batang = (x1, y1, z1, x2, y2, z2) => {
    const a = new THREE.Vector3(x1, y1, z1), b = new THREE.Vector3(x2, y2, z2), d = b.clone().sub(a);
    const m = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, d.length(), 6), besi);
    m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); g.add(m);
  };
  batang(0, 0.47, -0.62, 0, 0.55, -0.05); batang(0, 0.55, -0.05, 0, 1.0, -0.1); batang(0, 1.0, -0.1, 0, 1.0, 0.45);
  batang(0, 0.55, -0.05, 0, 1.0, 0.45); batang(0, 1.0, 0.45, 0, 0.47, 0.62); batang(0, 1.0, 0.45, 0, 1.22, 0.5);
  batang(-0.3, 1.22, 0.5, 0.3, 1.22, 0.5); batang(0, 0.47, -0.62, 0, 1.0, -0.1);
  const sadel = new THREE.Mesh(new THREE.BoxGeometry(0.2, 0.07, 0.34), new THREE.MeshStandardMaterial({ color: 0x3a2a1a })); sadel.position.set(0, 1.06, -0.12); g.add(sadel);
  g.traverse((o) => { if (o.isMesh) o.castShadow = true; });
  return g;
}
function buatModel(jenis) {
  if (jenis === "sepeda") return sepedaProsedural(0x2e9e5b);
  const glb = jenis === "motor" ? klonKendaraanGLB("motor", 2.17, 0xc8102e) : klonKendaraanGLB("mobil", 3.0, 0x1d5a8f); // -> {g, scene}
  return glb ? glb.g : sepedaProsedural(jenis === "motor" ? 0xc8102e : 0x1d5a8f);
}

/* ---------- naik / turun ---------- */
function mulai(jenis) {
  berhenti(true);
  aktif = jenis; const J = JENIS[jenis];
  LAJU.kendaraan = J.laju; POSE.naik = J.duduk; POSE.duduk = !J.sembunyi; POSE.sembunyi = J.sembunyi;
  model = buatModel(jenis); scene.add(model);
  toast("Naik " + J.nama.toLowerCase() + " — jalan " + J.laju.toString().replace(".", ",") + "x lebih cepat");
  segarTombol();
}
function berhenti(diam) {
  if (model) { scene.remove(model); model = null; }
  if (aktif && !diam) toast("Turun dari " + JENIS[aktif].nama.toLowerCase());
  aktif = null; LAJU.kendaraan = 1; POSE.naik = 0; POSE.duduk = false; POSE.sembunyi = false;
  segarTombol();
}
export function kodePribadi() { return aktif ? "pribadi:" + aktif : ""; }

/* model mengikuti pemain tiap frame (3rd Person); 1st Person: disembunyikan */
(function ikut() {
  if (model) {
    model.visible = modeKamera === "ketiga";
    model.position.set(fp.x, (fp.y || 0) + 0.02, fp.z); model.rotation.y = tp.hadap;
  }
  requestAnimationFrame(ikut);
})();

/* ---------- tombol ---------- */
const bungkus = document.createElement("div"); bungkus.id = "kendarai"; bungkus.hidden = true;
($("#hud") || document.body).appendChild(bungkus);
let menuTerbuka = false;
function dimiliki() { return URUT.filter((j) => jumlahDiTas(j) > 0); }
function bolehBerkendara() { return (modeKamera === "orang" || modeKamera === "ketiga") && !diInterior && !sedangNaik(); }
function segarTombol() {
  const punya = dimiliki();
  bungkus.hidden = !(aktif || (punya.length && bolehBerkendara()));
  if (bungkus.hidden) return;
  let h;
  if (aktif) h = '<button type="button" data-turun="1">' + ikon(aktif, 22) + "<span>Turun</span></button>";
  else if (menuTerbuka && punya.length > 1) h = punya.map((j) => '<button type="button" data-naik="' + j + '">' + ikon(j, 22) + "<span>" + JENIS[j].nama + "</span></button>").join("");
  else h = '<button type="button" data-buka="1">' + ikon(punya[0], 22) + "<span>Kendarai</span></button>";
  if (bungkus.dataset.h !== h) {
    bungkus.dataset.h = h; bungkus.innerHTML = h;
    bungkus.querySelectorAll("button").forEach((b) => b.addEventListener("click", () => {
      if (b.dataset.turun) berhenti(false);
      else if (b.dataset.naik) { menuTerbuka = false; mulai(b.dataset.naik); }
      else { const p = dimiliki(); if (p.length > 1) { menuTerbuka = true; segarTombol(); } else if (p.length) mulai(p[0]); }
    }));
  }
}
setInterval(() => {
  if (aktif && !bolehBerkendara()) berhenti(true); // masuk rumah / naik bus: turun otomatis
  segarTombol();
}, 400);

/* ---------- kendaraan pemain lain (jaringan.js memanggil) ---------- */
const SPRITE_KEEP = (o) => o.isSprite;
export function pasangKendaraanPemain(p, jenis) {
  if (p.kendaraanJenis === jenis) return;
  if (p.kendaraanModel) { p.grup.remove(p.kendaraanModel); p.kendaraanModel = null; }
  p.kendaraanJenis = jenis || null;
  const J = JENIS[jenis];
  p.grup.traverse((o) => { if (o.isMesh && !SPRITE_KEEP(o) && !o.userData.kendaraan) o.visible = !(J && J.sembunyi); });
  if (!J) return;
  const m = buatModel(jenis); m.traverse((o) => { o.userData.kendaraan = true; });
  m.scale.multiplyScalar(1 / SKALA_KARAKTER); m.position.y = -(0.32 + J.duduk) / SKALA_KARAKTER;
  p.grup.add(m); p.kendaraanModel = m;
}
export const DUDUK = (jenis) => (JENIS[jenis] ? JENIS[jenis].duduk : 0);
