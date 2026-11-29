/* Negara Merdu — modul "pengingat" (29 Nov 2026).
   PENGINGAT ACARA KOTA. Dua cara:
   1) Notifikasi browser 10 menit sebelum acara (selama game terbuka di tab,
      juga di latar). Disimpan di perangkat; dijadwalkan ulang saat dibuka.
   2) Tambah ke kalender: file .ics berisi alarm 10 menit sebelum mulai —
      tetap berbunyi walau game ditutup (kalender HP yang mengingatkan).
   (Push saat aplikasi tertutup tanpa kalender butuh layanan Web Push di
   server — belum ada.) */
import { toast } from "./dompet.js";

const KUNCI = "merdu_pengingat_v1";
const MENIT_SEBELUM = 10;
let daftar = []; // {kunci, nama, tempat, mulai (ms UTC)}
try { daftar = JSON.parse(localStorage.getItem(KUNCI) || "[]").filter((x) => x.mulai > Date.now()); } catch (e) { daftar = []; }
const timer = new Map();
function simpan() { try { localStorage.setItem(KUNCI, JSON.stringify(daftar)); } catch (e) { /* penuh */ } }
function jadwalkan(x) {
  clearTimeout(timer.get(x.kunci));
  const tunggu = x.mulai - MENIT_SEBELUM * 60000 - Date.now();
  if (tunggu < -MENIT_SEBELUM * 60000) return;
  timer.set(x.kunci, setTimeout(() => {
    const teks = x.nama + " mulai " + MENIT_SEBELUM + " menit lagi di " + x.tempat;
    try { if ("Notification" in window && Notification.permission === "granted") new Notification("Negara Merdu", { body: teks, tag: x.kunci }); } catch (e) { /* HP tertentu hanya lewat service worker */ }
    toast(teks, 6000);
    daftar = daftar.filter((y) => y.kunci !== x.kunci); simpan();
  }, Math.max(0, Math.min(tunggu, 2147000000))));
}
daftar.forEach(jadwalkan);

export const sudahDiingatkan = (kunci) => daftar.some((x) => x.kunci === kunci);
export async function ingatkanNotifikasi(kunci, nama, tempat, mulai) {
  if ("Notification" in window && Notification.permission === "default") { try { await Notification.requestPermission(); } catch (e) { /* abaikan */ } }
  const x = { kunci, nama, tempat, mulai };
  daftar = daftar.filter((y) => y.kunci !== kunci).concat(x); simpan(); jadwalkan(x);
  const izin = "Notification" in window && Notification.permission === "granted";
  toast(izin ? "Siap! Kamu diingatkan " + MENIT_SEBELUM + " menit sebelum " + nama : "Diingatkan di dalam game " + MENIT_SEBELUM + " menit sebelum " + nama + " (izin notifikasi browser ditolak)", 4500);
}
export function batalIngatkan(kunci) { clearTimeout(timer.get(kunci)); daftar = daftar.filter((y) => y.kunci !== kunci); simpan(); toast("Pengingat dibatalkan"); }

/* File kalender .ics (RFC 5545) dengan VALARM. */
const escIcs = (t) => String(t).replace(/\\/g, "\\\\").replace(/[,;]/g, (c) => "\\" + c).replace(/\n/g, "\\n"); // RFC 5545 TEXT
const fmt = (ms) => new Date(ms).toISOString().replace(/[-:]/g, "").replace(/\.\d{3}/, "");
export function unduhKalender(kunci, nama, tempat, mulai, selesai) {
  const isi = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Negara Merdu//Acara Kota//ID", "CALSCALE:GREGORIAN", "BEGIN:VEVENT",
    "UID:" + kunci + "@merdu.id", "DTSTAMP:" + fmt(Date.now()), "DTSTART:" + fmt(mulai), "DTEND:" + fmt(selesai),
    "SUMMARY:" + escIcs(nama + " · Negara Merdu"), "LOCATION:" + escIcs(tempat + ", Negara Merdu (merdu.id)"),
    "DESCRIPTION:" + escIcs("Acara kota Negara Merdu. Buka merdu.id lalu Menu → Acara → Pergi."), "URL:https://merdu.id",
    "BEGIN:VALARM", "TRIGGER:-PT" + MENIT_SEBELUM + "M", "ACTION:DISPLAY", "DESCRIPTION:" + escIcs(nama + " sebentar lagi di Negara Merdu"), "END:VALARM",
    "END:VEVENT", "END:VCALENDAR"].join("\r\n");
  const url = URL.createObjectURL(new Blob([isi], { type: "text/calendar;charset=utf-8" }));
  const a = document.createElement("a"); a.href = url; a.download = "negara-merdu-" + kunci.replace(/[^a-z0-9]+/gi, "-") + ".ics";
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 5000);
  toast("File kalender diunduh — buka untuk menambahkan ke kalender HP (alarm " + MENIT_SEBELUM + " menit sebelumnya)", 5000);
}
