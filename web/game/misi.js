/* Negara Merdu — modul "misi" (29 Nov 2026).
   MISI HARIAN WARGA: tiap hari (tanggal WIB) 3 misi dipilih dari daftar
   secara deterministik — semua warga mendapat misi yang SAMA hari itu,
   jadi bisa saling bantu/obrolkan. Progres dari kejadian dompet.lapor()
   (naik/turun kendaraan, masuk bangunan, chat) dan jalan kaki. Hadiah
   masuk ke saldo Kartu Merdu; bonus bila ketiganya selesai. */
import { aturLencana, daftarTab, dengar, dompet, klaimMisi, lapor, rupiah, segarkanBilaTerbuka, simpan, toast } from "./dompet.js";
import { msBersama } from "./jamBersama.js";
import { ikon } from "./ikon.js";
import { fp, modeKamera } from "./kamera.js";
import { sedangNaik } from "./transportasi.js";

const KM = (m) => (m / 1000).toFixed(1).replace(".", ",");
const DAFTAR = [
  { id: "bus2", judul: "Anak Trans Merdu", desk: "Naik bus Trans Merdu 2 kali.", target: 2, hadiah: 2000, cek: (j, d) => (j === "naik" && d.jenis === "bus" ? 1 : 0) },
  { id: "krl1", judul: "Keliling Naik KRL", desk: "Naik KRL Merdu dari stasiun mana saja.", target: 1, hadiah: 2000, cek: (j, d) => (j === "naik" && d.jenis === "kereta" ? 1 : 0) },
  { id: "hub", judul: "Transit di Hub", desk: "Turun di Hub Trans Merdu.", target: 1, hadiah: 3000, cek: (j, d) => (j === "turun" && /Hub/.test(d.tujuan) ? 1 : 0) },
  { id: "utara", judul: "Main ke Utara", desk: "Naik KRL lalu turun di Stasiun Merdu Utara.", target: 1, hadiah: 4000, cek: (j, d) => (j === "turun" && d.tujuan === "Stasiun Merdu Utara" ? 1 : 0) },
  { id: "pasar", judul: "Belanja ke Pasar", desk: "Turun di Halte Pasar.", target: 1, hadiah: 3000, cek: (j, d) => (j === "turun" && /Pasar/.test(d.tujuan) ? 1 : 0) },
  { id: "jalan1", judul: "Jalan Santai", desk: "Jalan kaki 1 km keliling negara.", target: 1000, hadiah: 2000, satuan: "m", cek: (j, d) => (j === "jalan" ? d.m : 0) },
  { id: "jalan3", judul: "Jalan Sehat", desk: "Jalan kaki 3 km.", target: 3000, hadiah: 4000, satuan: "m", cek: (j, d) => (j === "jalan" ? d.m : 0) },
  { id: "jauh", judul: "Penjelajah Kota", desk: "Tempuh 5 km dengan bus atau KRL (boleh beberapa perjalanan).", target: 5000, hadiah: 4000, satuan: "m", cek: (j, d) => (j === "turun" ? d.jarak : 0) },
  { id: "mall", judul: "Cuci Mata", desk: "Masuk ke Merdu Mall.", target: 1, hadiah: 2000, cek: (j, d) => (j === "masuk" && d.tempat === "mall" ? 1 : 0) },
  { id: "istana", judul: "Sowan ke Istana", desk: "Berkunjung ke dalam Istana Negara.", target: 1, hadiah: 2000, cek: (j, d) => (j === "masuk" && d.tempat === "istana" ? 1 : 0) },
  { id: "tamu", judul: "Silaturahmi", desk: "Bertamu ke rumah 2 warga.", target: 2, hadiah: 3000, cek: (j, d) => (j === "masuk" && d.tempat === "rumah" ? 1 : 0) },
  { id: "acara", judul: "Warga Guyub", desk: "Datang ke acara kota yang sedang berlangsung (lihat Menu → Acara).", target: 1, hadiah: 5000, cek: (j) => (j === "acara" ? 1 : 0) },
  { id: "kerja", judul: "Kerja Keras", desk: "Dapatkan Rp 10.000 dari pekerjaan (Dompet → Kerja).", target: 10000, hadiah: 3000, satuan: "rp", cek: (j, d) => (j === "kerja" ? d.n : 0) },
  { id: "foto", judul: "Fotografer Kota", desk: "Ambil 3 foto Negara Merdu dengan tombol kamera di atas.", target: 3, hadiah: 2000, cek: (j) => (j === "foto" ? 1 : 0) },
  { id: "sapa", judul: "Sapa Tetangga", desk: "Kirim pesan di chat (perlu masuk akun warga).", target: 1, hadiah: 2000, cek: (j) => (j === "chat" ? 1 : 0) },
];
const BONUS = 5000;

/* Tanggal WIB hari ini, "YYYY-MM-DD". */
function hariIni() { const d = dompet(); return (d.server && d.tglServer) || new Date(msBersama() + 7 * 3600e3).toISOString().slice(0, 10); }
function hashStr(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
/* 3 misi hari ini: deterministik dari tanggal (sama untuk semua warga). */
function misiHari(tgl) {
  const pool = DAFTAR.map((m) => m.id), hasil = [];
  let h = hashStr("merdu" + tgl);
  while (hasil.length < 3) { h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0; const i = h % pool.length; hasil.push(pool.splice(i, 1)[0]); }
  return hasil;
}
/* Keadaan misi hari ini. Mode server: daftar & status klaim dari server
   (dihitung ulang di sana dengan algoritma yang sama); kemajuan di perangkat. */
function keadaan() {
  const d = dompet(), tgl = hariIni();
  const ids = d.server && d.misiHari && d.misiHari.length ? d.misiHari : misiHari(tgl);
  if (!d.misi || d.misi.tgl !== tgl || d.misi.daftar.map((x) => x.id).join() !== ids.join()) {
    const lama = d.misi && d.misi.tgl === tgl ? d.misi.daftar : [];
    d.misi = { tgl, daftar: ids.map((id) => ({ id, n: (lama.find((x) => x.id === id) || {}).n || 0, ambil: false })), bonus: false };
    simpan();
  }
  if (d.server && d.klaim) { for (const x of d.misi.daftar) x.ambil = d.klaim.includes(x.id); d.misi.bonus = d.klaim.includes("bonus"); }
  return d.misi;
}
const def = (id) => DAFTAR.find((m) => m.id === id);
function perbaruiLencana() { const k = keadaan(); aturLencana(k.daftar.some((x) => x.n >= def(x.id).target && !x.ambil)); }

dengar((jenis, d) => {
  const k = keadaan(); let berubah = false;
  for (const x of k.daftar) {
    const m = def(x.id); if (!m || x.n >= m.target) continue;
    const tambah = m.cek(jenis, d); if (!tambah) continue;
    x.n = Math.min(m.target, x.n + tambah); berubah = true;
    if (x.n >= m.target) toast("Misi selesai: " + m.judul + " · ambil hadiah " + rupiah(m.hadiah) + " di Dompet");
  }
  if (berubah) { simpan(); perbaruiLencana(); segarkanBilaTerbuka(); }
});

/* jalan kaki: jarak fp di mode 1st/3rd Person, bukan saat menumpang */
let lalu = null, akumulasi = 0;
setInterval(() => {
  if ((modeKamera !== "orang" && modeKamera !== "ketiga") || sedangNaik()) { lalu = null; return; }
  if (lalu) { const d = Math.hypot(fp.x - lalu.x, fp.z - lalu.z); if (d < 15) akumulasi += d; }
  lalu = { x: fp.x, z: fp.z };
  if (akumulasi >= 20) { const m = akumulasi; akumulasi = 0; lapor("jalan", { m }); }
}, 500);

let sedangKlaim = false;
async function ambil(id) {
  const k = keadaan(), x = k.daftar.find((y) => y.id === id), m = def(id);
  if (!x || x.ambil || x.n < m.target || sedangKlaim) return;
  sedangKlaim = true;
  const bonusLokal = !k.bonus && k.daftar.every((y) => y.ambil || y === x) ? BONUS : 0;
  const hasil = await klaimMisi(id, m.hadiah, m.judul, bonusLokal);
  sedangKlaim = false;
  if (hasil) {
    x.ambil = true; toast("Hadiah " + rupiah(hasil.n) + " masuk ke Kartu Merdu");
    if (hasil.bonus) { k.bonus = true; toast("Semua misi hari ini selesai! Bonus " + rupiah(BONUS)); }
  }
  simpan(); perbaruiLencana(); segarkanBilaTerbuka();
}
dengar((j) => { if (j === "dompet-dimuat") perbaruiLencana(); });
function sisaHari() {
  const kini = Date.now() + 7 * 3600e3, besok = Math.ceil(kini / 86400e3) * 86400e3, d = (besok - kini) / 1000;
  return Math.floor(d / 3600) + " jam " + Math.floor((d % 3600) / 60) + " mnt";
}
daftarTab("misi", (el) => {
  const k = keadaan();
  let h = '<div class="dompet-judul">Misi hari ini · ganti dalam ' + sisaHari() + '</div>';
  for (const x of k.daftar) {
    const m = def(x.id), sel = x.n >= m.target, pr = Math.min(1, x.n / m.target);
    const teksN = m.satuan === "m" ? KM(x.n) + " / " + KM(m.target) + " km" : m.satuan === "rp" ? rupiah(x.n) + " / " + rupiah(m.target) : x.n + " / " + m.target;
    h += '<div class="misi' + (sel ? " selesai" : "") + '"><b>' + m.judul + '</b><p>' + m.desk + '</p><div class="bar"><i style="width:' + (pr * 100).toFixed(0) + '%"></i></div>' +
      '<div class="misi-kaki"><span>' + teksN + ' · hadiah ' + rupiah(m.hadiah) + '</span>' +
      (x.ambil ? '<span class="sudah-ambil">' + ikon("centang", 14) + " Sudah diambil</span>" : sel ? '<button class="dompet-tombol" data-ambil="' + m.id + '">Ambil hadiah</button>' : "<span></span>") + "</div></div>";
  }
  h += '<div class="dompet-kosong">Selesaikan ketiganya untuk bonus ' + rupiah(BONUS) + (k.bonus ? " · bonus sudah diterima" : "") + '. Misi sama untuk semua warga hari ini.</div>';
  el.innerHTML = h;
  el.querySelectorAll("[data-ambil]").forEach((b) => b.addEventListener("click", () => ambil(b.dataset.ambil)));
});
perbaruiLencana();
