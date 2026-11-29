/* Negara Merdu — modul "belanja" (29 Nov 2026).
   WARUNG & BELANJA: saldo Kartu Merdu kini bisa dibelanjakan.
   - Kaki lima plaza: makanan & minuman (dimakan -> jalan lebih cepat 2 mnt).
   - Pasar Desa & Koperasi: sembako (disimpan di tas).
   - Panggung / lapangan saat acara: tiket (masuk area depan panggung).
   - Merdu Mall: perabot rumah & dealer kendaraan pribadi.
   Dekat toko muncul tombol "Belanja"; isi tas di Dompet -> Tas.
   Harga & batas jumlah ditentukan server (goserver/internal/dompet/belanja.go);
   KATALOG di sini WAJIB sinkron (id, harga, maks, habis). */
import { $, JALAN, PUSAT_X, PUSAT_Z, sudutBlok } from "./inti.js";
import { beliBarang, bukaDompet, daftarTab, dompet, esc, jumlahDiTas, lapor, pakaiBarang, rupiah, segarkanBilaTerbuka, toast } from "./dompet.js";
import { LAJU, fp, modeKamera } from "./kamera.js";
import { diInterior, interiorKonteks } from "./rumah.js";
import { sedangNaik } from "./transportasi.js";
import { statusAcara, TEMPAT_ACARA } from "./acara.js";
import { ikon } from "./ikon.js";

export const KATALOG = [
  { id: "es_teh", nama: "Es Teh Manis", harga: 3000, kategori: "makanan", maks: 10, habis: true, efek: 1.25 },
  { id: "kopi", nama: "Kopi Tubruk", harga: 5000, kategori: "makanan", maks: 10, habis: true, efek: 1.35 },
  { id: "bakso", nama: "Bakso Urat", harga: 12000, kategori: "makanan", maks: 10, habis: true, efek: 1.3 },
  { id: "sate", nama: "Sate Ayam", harga: 15000, kategori: "makanan", maks: 10, habis: true, efek: 1.3 },
  { id: "martabak", nama: "Martabak Manis", harga: 18000, kategori: "makanan", maks: 10, habis: true, efek: 1.4 },
  { id: "beras", nama: "Beras 5 kg", harga: 14000, kategori: "sembako", maks: 20, habis: false },
  { id: "telur", nama: "Telur 1 kg", harga: 28000, kategori: "sembako", maks: 20, habis: false },
  { id: "minyak", nama: "Minyak Goreng 2 L", harga: 18000, kategori: "sembako", maks: 20, habis: false },
  { id: "gula", nama: "Gula 1 kg", harga: 15000, kategori: "sembako", maks: 20, habis: false },
  { id: "tiket_konser", nama: "Tiket Konser Rakyat", harga: 5000, kategori: "tiket", maks: 5, habis: true, acara: "konser" },
  { id: "tiket_layar", nama: "Tiket Layar Tancap", harga: 3000, kategori: "tiket", maks: 5, habis: true, acara: "nobar" },
  { id: "tanaman", nama: "Tanaman Hias", harga: 75000, kategori: "perabot", maks: 4, habis: false },
  { id: "lampu_hias", nama: "Lampu Hias", harga: 120000, kategori: "perabot", maks: 4, habis: false },
  { id: "karpet", nama: "Karpet Motif", harga: 200000, kategori: "perabot", maks: 2, habis: false },
  { id: "lukisan", nama: "Lukisan Pemandangan", harga: 250000, kategori: "perabot", maks: 4, habis: false },
  { id: "rak_buku", nama: "Rak Buku", harga: 350000, kategori: "perabot", maks: 2, habis: false },
  { id: "meja_makan", nama: "Meja Makan", harga: 500000, kategori: "perabot", maks: 1, habis: false },
  { id: "sofa", nama: "Sofa Empuk", harga: 900000, kategori: "perabot", maks: 2, habis: false },
  { id: "tv", nama: "TV Layar Lebar", harga: 1500000, kategori: "perabot", maks: 1, habis: false },
  { id: "sepeda", nama: "Sepeda Onthel", harga: 300000, kategori: "kendaraan", maks: 1, habis: false },
  { id: "motor", nama: "Motor Bebek", harga: 2000000, kategori: "kendaraan", maks: 1, habis: false },
  { id: "mobil", nama: "Mobil Keluarga", harga: 6000000, kategori: "kendaraan", maks: 1, habis: false },
];
export const barang = (id) => KATALOG.find((b) => b.id === id);

const blok = (k, b) => { const s = sudutBlok(k, b); return { x: s.x + JALAN / 2, z: s.z + JALAN + 35 }; };
/* Toko: tempat + kategori yang dijual. r = radius jangkau (m). */
const TOKO = [
  { id: "kakilima", nama: "Kaki Lima Plaza", x: PUSAT_X + 86, z: PUSAT_Z + 34, r: 40, kategori: ["makanan"] },
  { id: "pasar", nama: "Pasar Desa", ...blok(28, 28), r: 55, kategori: ["sembako", "makanan"] },
  { id: "koperasi", nama: "Koperasi Desa Merah Putih", ...blok(36, 12), r: 55, kategori: ["sembako"] },
];
/* Toko yang bisa dipakai di posisi pemain sekarang (null bila tidak ada). */
export function tokoDekat() {
  if (diInterior && interiorKonteks && interiorKonteks.jenis === "mall") return { id: "mall", nama: "Merdu Mall", kategori: ["perabot", "kendaraan", "makanan"] };
  if (diInterior || sedangNaik() || (modeKamera !== "orang" && modeKamera !== "ketiga")) return null;
  for (const t of TOKO) if (Math.hypot(fp.x - t.x, fp.z - t.z) < t.r) return t;
  for (const s of statusAcara()) { // loket tiket di lokasi acara yang sedang berlangsung
    if (!s.live) continue;
    const tiket = KATALOG.find((b) => b.acara === s.a.id), T = TEMPAT_ACARA[s.a.tempat];
    if (tiket && T && Math.hypot(fp.x - T.x, fp.z - T.z) < 70) return { id: "loket", nama: "Loket " + s.a.nama, kategori: ["tiket", "makanan"], hanya: tiket.id };
  }
  return null;
}

/* ---------- tombol "Belanja" mengambang ---------- */
const tombol = document.createElement("button");
tombol.id = "tombol-belanja"; tombol.type = "button"; tombol.hidden = true;
($("#hud") || document.body).appendChild(tombol);
let tokoAktif = null;
setInterval(() => {
  const t = tokoDekat();
  tokoAktif = t;
  tombol.hidden = !t;
  if (t && tombol.dataset.toko !== t.id) { tombol.dataset.toko = t.id; tombol.innerHTML = ikon("keranjang", 18) + "<span>Belanja · " + esc(t.nama) + "</span>"; }
}, 500);
tombol.addEventListener("click", () => bukaDompet("tas"));

/* ---------- makan & tiket ---------- */
async function pakai(b) {
  if (b.kategori === "tiket") {
    const s = statusAcara().find((x) => x.live && x.a.id === b.acara);
    if (!s) { toast(b.nama + " hanya bisa dipakai saat acaranya berlangsung"); return; }
    const T = TEMPAT_ACARA[s.a.tempat];
    if (Math.hypot(fp.x - T.x, fp.z - T.z) > 80) { toast("Datang dulu ke " + T.nama); return; }
    if (!(await pakaiBarang(b))) return;
    fp.x = T.x - 9; fp.z = T.z; fp.y = 0; fp.yaw = -Math.PI / 2; // area depan panggung / layar
    toast("Tiket dipindai. Selamat menikmati " + s.a.nama + " dari barisan depan!");
    lapor("acara", { id: s.a.id }); return;
  }
  if (!(await pakaiBarang(b))) return;
  LAJU.bonus = b.efek || 1.2; LAJU.bonusSampai = performance.now() + 120000;
  toast("Nyam! " + b.nama + " — kenyang, jalan lebih cepat 2 menit");
  lapor("makan", { id: b.id });
}
async function beli(b) {
  const r = await beliBarang(b);
  if (!r) return;
  toast("Dibeli: " + b.nama + " · sisa saldo " + rupiah(dompet().saldo));
  lapor("beli", { id: b.id, kategori: b.kategori, harga: b.harga });
  segarkanBilaTerbuka();
}

/* ---------- tab Tas (isi tas + etalase toko terdekat) ---------- */
const LABEL = { makanan: "Makanan & minuman", sembako: "Sembako", tiket: "Tiket acara", perabot: "Perabot rumah", kendaraan: "Kendaraan pribadi" };
daftarTab("tas", (el) => {
  const d = dompet(), t = tokoDekat();
  let h = '<div class="dompet-ringkas"><div><b>' + rupiah(d.saldo).replace("Rp ", "") + "</b>saldo (Rp)</div><div><b>" +
    d.tas.reduce((a, x) => a + x.jumlah, 0) + "</b>barang di tas</div><div><b>" + (t ? "Buka" : "—") + "</b>" + (t ? esc(t.nama) : "tidak di toko") + "</div></div>";
  if (t) {
    h += '<div class="dompet-judul">Etalase · ' + esc(t.nama) + "</div>";
    for (const kat of t.kategori) {
      const isi = KATALOG.filter((b) => b.kategori === kat && (!t.hanya || kat !== "tiket" || b.id === t.hanya));
      if (!isi.length) continue;
      h += '<div class="toko-kat">' + LABEL[kat] + "</div>";
      for (const b of isi) {
        const n = jumlahDiTas(b.id), penuh = n >= b.maks;
        h += '<div class="toko-baris"><span class="toko-ikon">' + ikon(b.id, 26) + "</span><span>" + esc(b.nama) + "<small>" + rupiah(b.harga) + (n ? " · punya " + n : "") + "</small></span>" +
          '<button type="button" class="dompet-tombol" data-beli="' + b.id + '"' + (penuh || d.saldo < b.harga ? " disabled" : "") + ">" + (penuh ? (b.maks === 1 ? "Dimiliki" : "Penuh") : "Beli") + "</button></div>";
      }
    }
  } else {
    h += '<div class="dompet-kosong">Datang ke toko untuk belanja: Kaki Lima Plaza (makanan), Pasar Desa & Koperasi (sembako), Merdu Mall (perabot & kendaraan), loket di lokasi acara (tiket). Tombol "Belanja" muncul saat kamu dekat.</div>';
  }
  h += '<div class="dompet-judul">Isi tas</div>';
  if (!d.tas.length) h += '<div class="dompet-kosong">Tas masih kosong.</div>';
  for (const x of d.tas) {
    const b = barang(x.barang); if (!b) continue;
    const aksi = b.habis ? (b.kategori === "tiket" ? "Pakai" : "Makan") : null;
    h += '<div class="toko-baris"><span class="toko-ikon">' + ikon(b.id, 26) + "</span><span>" + esc(b.nama) + "<small>× " + x.jumlah + " · " + LABEL[b.kategori] + "</small></span>" +
      (aksi ? '<button type="button" class="dompet-tombol sekunder" data-pakai="' + b.id + '">' + aksi + "</button>" : "<span></span>") + "</div>";
  }
  el.innerHTML = h;
  el.querySelectorAll("[data-beli]").forEach((btn) => btn.addEventListener("click", () => { btn.disabled = true; beli(barang(btn.dataset.beli)); }));
  el.querySelectorAll("[data-pakai]").forEach((btn) => btn.addEventListener("click", () => { btn.disabled = true; pakai(barang(btn.dataset.pakai)).finally(segarkanBilaTerbuka); }));
});
