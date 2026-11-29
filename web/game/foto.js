/* Negara Merdu — modul "foto" (29 Nov 2026).
   FOTO & BERBAGI: tombol kamera di HUD menjepret pemandangan 3D (tanpa UI),
   menambah bingkai merek @negaramerdu · merdu.id, nama warga, tanggal &
   cuaca, lalu bisa dibagikan langsung (Web Share: TikTok/IG/WA di HP)
   atau disimpan sebagai JPG. */
import { $ } from "./inti.js";
import { camera, renderer, scene } from "./bersama.js";
import { sesi } from "./ui.js";
import { lapor } from "./dompet.js";
import { namaCuaca } from "./cuaca.js";

let blobTerakhir = null, urlTerakhir = null;
($("#hud") || document.body).appendChild($("#foto-overlay")); // keluar dari bar atas (backdrop-filter membuat position:fixed terpotong)

function jepret() {
  renderer.render(scene, camera); // render segar lalu baca SEBELUM buffer dibersihkan (preserveDrawingBuffer = false)
  const src = renderer.domElement, W = src.width, H = src.height;
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const c = cv.getContext("2d");
  c.drawImage(src, 0, 0);
  // bingkai merek di bawah
  const s = Math.max(1, W / 900), tinggi = 64 * s;
  const g = c.createLinearGradient(0, H - tinggi * 1.6, 0, H);
  g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.62)");
  c.fillStyle = g; c.fillRect(0, H - tinggi * 1.6, W, tinggi * 1.6);
  c.fillStyle = "#fff"; c.textBaseline = "alphabetic";
  c.font = "800 " + 26 * s + "px system-ui, sans-serif"; c.fillText("Negara Merdu", 22 * s, H - 34 * s);
  c.font = "600 " + 15 * s + "px system-ui, sans-serif"; c.globalAlpha = 0.9;
  const tgl = new Date().toLocaleString("id-ID", { day: "numeric", month: "long", year: "numeric", hour: "2-digit", minute: "2-digit" });
  c.fillText((sesi.saya ? "@" + sesi.saya.username + " · " : "") + tgl + " · " + namaCuaca(), 22 * s, H - 14 * s);
  c.textAlign = "right"; c.font = "700 " + 17 * s + "px system-ui, sans-serif"; c.globalAlpha = 1;
  c.fillText("@negaramerdu · merdu.id", W - 22 * s, H - 16 * s);
  return cv;
}
function tampil(cv) {
  cv.toBlob((b) => {
    if (!b) return;
    blobTerakhir = b;
    if (urlTerakhir) URL.revokeObjectURL(urlTerakhir);
    urlTerakhir = URL.createObjectURL(b);
    $("#foto-hasil").src = urlTerakhir;
    const a = $("#foto-simpan"); a.href = urlTerakhir; a.download = "negara-merdu-" + Date.now() + ".jpg";
    const bisaBagi = !!(navigator.canShare && navigator.canShare({ files: [new File([b], "negara-merdu.jpg", { type: "image/jpeg" })] }));
    $("#foto-bagikan").hidden = !bisaBagi;
    $("#foto-overlay").hidden = false;
  }, "image/jpeg", 0.9);
}
$("#tombol-foto").addEventListener("click", () => {
  const k = document.createElement("div"); k.id = "kilat-foto"; document.body.appendChild(k); setTimeout(() => k.remove(), 400);
  try { tampil(jepret()); lapor("foto"); } catch (e) { console.error("Foto gagal:", e); }
});
$("#foto-tutup").addEventListener("click", () => { $("#foto-overlay").hidden = true; });
$("#foto-overlay").addEventListener("click", (e) => { if (e.target === e.currentTarget) $("#foto-overlay").hidden = true; });
$("#foto-bagikan").addEventListener("click", async () => {
  if (!blobTerakhir) return;
  try {
    await navigator.share({ files: [new File([blobTerakhir], "negara-merdu.jpg", { type: "image/jpeg" })], title: "Negara Merdu", text: "Main di Negara Merdu! merdu.id @negaramerdu" });
  } catch (e) { /* dibatalkan pengguna */ }
});
