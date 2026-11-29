/* Negara Merdu — modul "rumahSaya" (29 Nov 2026).
   HIAS RUMAH: warga mengecat dinding & atap rumahnya sendiri dari Dompet
   Warga -> Rumah. Disimpan di server (POST /api/rumah-saya, bagian dari
   rupa warga) sehingga SEMUA pemain melihat warna yang sama; rumah di
   layar sendiri langsung berganti tanpa muat ulang. */
import { sesi } from "./ui.js";
import { daftarTab, segarkanBilaTerbuka, toast } from "./dompet.js";
import { catUlangRumahWarga, rumahKlik } from "./rumah.js";
import { fp, modeKamera, fokusKe } from "./kamera.js";
import { sedangNaik } from "./transportasi.js";
import { htmlPerabot, ikatPerabot } from "./perabot.js";

const DINDING = ["#f4efe4", "#f2d9a8", "#e8b4a0", "#cfe3c6", "#bcd5e8", "#d9c8e8", "#f6e27a", "#e9a86b", "#9fb8a3", "#8fa3b8", "#c9c2b5", "#7d6b5d"];
const ATAP = ["#b5533c", "#8c3b2a", "#5d666e", "#2f3a40", "#3f6b4f", "#2b4a6f", "#7a4a21", "#a0a0a0", "#c08a3e", "#6b2e4f"];
const pilihan = { dinding: null, atap: null, dimuat: "" };

function rumahku() { return sesi.saya ? rumahKlik.find((r) => r.userData.pemilik && r.userData.pemilik.username === sesi.saya.username) : null; }
function muatPilihan() {
  const r = rumahku(), u = sesi.saya && sesi.saya.username;
  if (!u || pilihan.dimuat === u) return;
  const rupa = (r && r.userData.pemilik.rupa) || (sesi.saya && sesi.saya.rupa) || {};
  pilihan.dinding = rupa.warna_dinding || null; pilihan.atap = rupa.warna_atap || null; pilihan.dimuat = u;
}
function swatch(daftar, kunci) {
  return '<div class="sw-rumah">' + ['<button type="button" class="sw-bawaan' + (!pilihan[kunci] ? " pilih" : "") + '" data-k="' + kunci + '" data-w="">Bawaan</button>']
    .concat(daftar.map((w) => '<button type="button" class="' + (pilihan[kunci] === w ? "pilih" : "") + '" data-k="' + kunci + '" data-w="' + w + '" style="background:' + w + '" aria-label="' + w + '"></button>')).join("") + "</div>";
}
function pratinjau() { // ikon rumah kecil dengan warna pilihan
  const d = pilihan.dinding || "#f4efe4", a = pilihan.atap || "#5d666e";
  return '<svg viewBox="0 0 120 80" width="120" height="80" aria-hidden="true"><polygon points="10,38 60,8 110,38" fill="' + a + '"/><rect x="20" y="38" width="80" height="36" fill="' + d + '" stroke="#0002"/><rect x="52" y="50" width="16" height="24" fill="#7a4a21"/><rect x="28" y="46" width="16" height="12" fill="#bfe6f8"/><rect x="76" y="46" width="16" height="12" fill="#bfe6f8"/></svg>';
}
async function simpanCat(el) {
  const b = el.querySelector("#simpan-rumah"); b.disabled = true; b.textContent = "Menyimpan…";
  try {
    const r = await fetch("/api/rumah-saya", {
      method: "POST", headers: { "Content-Type": "application/json", Authorization: "Bearer " + sesi.token },
      body: JSON.stringify({ warna_dinding: pilihan.dinding || "", warna_atap: pilihan.atap || "" }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok || !d.ok) throw new Error(d.error || "Gagal menyimpan");
    if (sesi.saya) sesi.saya.rupa = d.rupa || null;
    catUlangRumahWarga(sesi.saya.username, d.rupa || {});
    toast("Rumahmu sudah dicat ulang — warga lain melihatnya setelah muat ulang");
  } catch (e) { toast("Gagal menyimpan cat rumah: " + e.message); }
  segarkanBilaTerbuka();
}
function pergiKeRumah() {
  const r = rumahku(); if (!r) return;
  const p = r.userData.pintu;
  if ((modeKamera === "orang" || modeKamera === "ketiga") && !sedangNaik()) { fp.x = p.x; fp.z = p.z + 3; fp.y = 0; fp.yaw = 0; }
  else fokusKe(p.x, p.z, 40);
  document.querySelector("#panel-dompet").hidden = true;
}
daftarTab("rumah", (el) => {
  if (!sesi.saya) { el.innerHTML = '<div class="dompet-kosong">Masuk pakai Kartu Warga Negara dulu untuk mengecat rumahmu.</div>'; return; }
  muatPilihan();
  const r = rumahku();
  el.innerHTML = '<div class="pratinjau-rumah">' + pratinjau() + '<div><b>Rumah @' + sesi.saya.username + "</b><small>" +
    (r ? "Warna terlihat oleh semua warga." : "Rumahmu belum termuat di kota.") + "</small></div></div>" +
    '<div class="dompet-judul">Cat dinding</div>' + swatch(DINDING, "dinding") +
    '<div class="dompet-judul">Warna atap</div>' + swatch(ATAP, "atap") +
    '<div style="display:flex;gap:8px;margin-top:12px"><button type="button" class="dompet-tombol" id="simpan-rumah">Simpan cat</button>' +
    '<button type="button" class="dompet-tombol sekunder" id="ke-rumah"' + (r ? "" : " disabled") + ">Pergi ke rumahku</button></div>" +
    htmlPerabot();
  ikatPerabot(el);
  el.querySelectorAll(".sw-rumah button").forEach((b) => b.addEventListener("click", () => {
    pilihan[b.dataset.k] = b.dataset.w || null;
    const rr = rumahku(); if (rr) catUlangRumahWarga(sesi.saya.username, { warna_dinding: pilihan.dinding, warna_atap: pilihan.atap }); // pratinjau langsung di kota
    segarkanBilaTerbuka();
  }));
  el.querySelector("#simpan-rumah").addEventListener("click", () => simpanCat(el));
  el.querySelector("#ke-rumah").addEventListener("click", pergiKeRumah);
});
