/* Negara Merdu — modul "kasWarga" (29 Nov 2026).
   KAS PAJAK WARGA di panel Pembangunan: pendapatan negara dari aktivitas
   warga di game (tarif bus & KRL, PPN 11% belanja, iuran gotong royong),
   dicatat terpisah dari Kas Negara IG (like & share). Tiap fasilitas yang
   belum berdiri menampilkan iuran warga + tombol Iuran (Rp 1rb/5rb/10rb/
   50rb). Pemakaiannya diputuskan Pak Presiden. */
import { KAIT_PEMBANGUNAN, elemenBangun, gambarPanelPembangunan } from "./ui.js";
import { iuran, rupiah, toast } from "./dompet.js";
import { elemenIkon } from "./ikon.js";

let kas = null;
async function muatKas() {
  try { const r = await fetch("/api/kas-warga"); if (r.ok) kas = await r.json(); } catch (e) { /* luring */ }
}
const NOMINAL = [1000, 5000, 10000, 50000];

KAIT_PEMBANGUNAN.tambahan = (isi, d) => {
  if (!kas) { muatKas().then(() => { if (kas) gambarPanelPembangunan(d); }); return; }
  // ringkasan kas di atas daftar fasilitas
  const kotak = elemenBangun("div", "kas-warga");
  kotak.append(elemenBangun("b", "kas-warga-judul", "Kas Pajak Warga"),
    elemenBangun("div", "kas-warga-total", rupiah(kas.total)),
    elemenBangun("div", "kas-warga-rinci", "Tarif bus & KRL " + rupiah(kas.sumber.tarif || 0) + " · PPN belanja " + rupiah(kas.sumber.ppn || 0) + " · Iuran " + rupiah(kas.sumber.iuran || 0) +
      (kas.sumber.lowongan ? " · Dipakai upah lowongan " + rupiah(-kas.sumber.lowongan) : "")),
    elemenBangun("div", "kas-warga-rinci", "Hari ini +" + rupiah(kas.hari_ini || 0) + " · " + (kas.penyumbang || 0) + " warga ikut iuran. Terpisah dari Kas Negara (like & share); pemakaiannya diputuskan Pak Presiden."));
  const ringkas = isi.querySelector(".pembangunan-ringkasan");
  if (ringkas) ringkas.after(kotak); else isi.prepend(kotak);
  // iuran per fasilitas
  const baris = isi.querySelectorAll(".fasilitas-baris");
  (d.fasilitas || []).forEach((f, i) => {
    const el = baris[i]; if (!el || f.status === "terbangun" || f.voting) return;
    const kanan = el.querySelector(".fasilitas-kanan"); if (!kanan) return;
    const jml = kas.iuran[f.kunci] || 0;
    kanan.appendChild(elemenBangun("span", "fasilitas-tanggal", "Iuran warga " + rupiah(jml)));
    const tb = elemenBangun("button", "tombol-iuran"); tb.type = "button";
    tb.append(elemenIkon("koin", 14), document.createTextNode("Iuran"));
    const pilih = elemenBangun("div", "pilih-iuran"); pilih.hidden = true;
    for (const n of NOMINAL) {
      const b = elemenBangun("button", "", rupiah(n).replace("Rp ", "")); b.type = "button";
      b.addEventListener("click", async () => {
        pilih.querySelectorAll("button").forEach((x) => { x.disabled = true; });
        const j = await iuran(f.kunci, n);
        if (j) { toast("Terima kasih! Iuran " + rupiah(n) + " untuk " + f.nama + " · sisa saldo " + rupiah(j.saldo), 4000); kas.iuran[f.kunci] = j.iuran_fasilitas; kas.total += n; kas.sumber.iuran = (kas.sumber.iuran || 0) + n; }
        gambarPanelPembangunan(d);
      });
      pilih.appendChild(b);
    }
    tb.addEventListener("click", () => { pilih.hidden = !pilih.hidden; });
    kanan.append(tb, pilih);
  });
};
// segarkan data kas tiap panel dibuka (panel memanggil gambarPanelPembangunan sesudah fetch)
document.querySelector("#tombol-pembangunan").addEventListener("click", () => { kas = null; });

