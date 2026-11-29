/* Negara Merdu — modul "cuaca" (29 Nov 2026).
   CUACA BERSAMA: cerah, mendung, atau hujan — ditentukan dari JAM BERSAMA
   (jamBersama.js) per slot 20 menit lewat hash, jadi semua pemain melihat
   cuaca yang sama pada saat yang sama. Peralihan antarslot halus (90 dtk).
   Hujan: garis tetes jatuh di sekitar kamera (tidak di dalam interior /
   kabin kendaraan). Langit & cahaya diredupkan oleh bersama.terapkanCuaca. */
import { CUACA, camera, scene } from "./bersama.js";
import { tBersama } from "./jamBersama.js";
import { toast } from "./dompet.js";

const SLOT = 1200, PERALIHAN = 90;
const KEADAAN = {
  cerah: { mendung: 0, hujan: 0, nama: "Cerah" },
  berawan: { mendung: 0.35, hujan: 0, nama: "Berawan" },
  mendung: { mendung: 0.75, hujan: 0, nama: "Mendung" },
  hujan: { mendung: 1, hujan: 1, nama: "Hujan" },
};
function acak(n) { let h = Math.imul(n ^ 0x9e3779b9, 0x85ebca6b); h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35); h ^= h >>> 16; return (h >>> 0) / 4294967296; }
/* Cuaca pada slot ke-n (deterministik). Hujan cenderung datang sesudah mendung. */
function cuacaSlot(n) {
  const r = acak(n), lalu = acak(n - 1);
  if (r < 0.48) return "cerah";
  if (r < 0.66) return "berawan";
  if (r < 0.82) return "mendung";
  return lalu >= 0.48 ? "hujan" : "mendung"; // hujan tidak langsung dari langit cerah
}
export function cuacaKini(t) {
  const n = Math.floor(t / SLOT), f = Math.min(1, (t - n * SLOT) / PERALIHAN);
  const a = KEADAAN[cuacaSlot(n - 1)], b = KEADAAN[cuacaSlot(n)], e = f * f * (3 - 2 * f);
  return { mendung: a.mendung + (b.mendung - a.mendung) * e, hujan: a.hujan + (b.hujan - a.hujan) * e, nama: (f < 0.5 ? a : b).nama, kode: cuacaSlot(n) };
}

/* ---------- tetes hujan ---------- */
const N = 1600, KOTAK = 70, TINGGI = 40;
const pos = new Float32Array(N * 6), ofs = new Float32Array(N * 3);
for (let i = 0; i < N; i++) { ofs[i * 3] = (Math.random() - 0.5) * 2 * KOTAK; ofs[i * 3 + 1] = Math.random() * TINGGI; ofs[i * 3 + 2] = (Math.random() - 0.5) * 2 * KOTAK; }
const geo = new THREE.BufferGeometry(); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
const mat = new THREE.LineBasicMaterial({ color: 0xc4d2df, transparent: true, opacity: 0, depthWrite: false });
const tetes = new THREE.LineSegments(geo, mat); tetes.frustumCulled = false; tetes.visible = false; tetes.renderOrder = 3;
scene.add(tetes);
const _c = new THREE.Vector3();
let namaLalu = null;

/* dipanggil tiap frame dari main.js. dalam = pemain di interior / kabin kendaraan */
export function perbaruiCuaca(dt, dalam) {
  const c = cuacaKini(tBersama());
  CUACA.mendung = c.mendung; CUACA.hujan = c.hujan;
  if (namaLalu !== null && c.kode !== namaLalu) {
    if (c.kode === "hujan") toast("Hujan mulai turun di Negara Merdu — berteduh di halte atau naik bus");
    else if (namaLalu === "hujan") toast("Hujan reda");
  }
  namaLalu = c.kode;
  const tampil = c.hujan > 0.02 && !dalam;
  tetes.visible = tampil;
  if (!tampil) return;
  mat.opacity = 0.5 * c.hujan;
  camera.getWorldPosition(_c);
  const jatuh = 38 * dt, mx = _c.x, my = _c.y, mz = _c.z;
  for (let i = 0; i < N; i++) {
    let y = ofs[i * 3 + 1] - jatuh; if (y < 0) y += TINGGI; ofs[i * 3 + 1] = y;
    const x = mx + ofs[i * 3], z = mz + ofs[i * 3 + 2];
    const yy = my - 12 + y, k = i * 6;
    pos[k] = x; pos[k + 1] = yy; pos[k + 2] = z; pos[k + 3] = x + 0.08; pos[k + 4] = yy + 1.1; pos[k + 5] = z + 0.05;
  }
  geo.attributes.position.needsUpdate = true;
}
export function namaCuaca() { return cuacaKini(tBersama()).nama; }
