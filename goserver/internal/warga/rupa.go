package warga

import (
	"encoding/json"
	"net/http"
	"regexp"
)

// Rupa: kustom karakter tambahan saat daftar / lengkapi profil, di luar
// warna baju, warna kulit, dan topi (kolom lama). Disimpan sebagai JSON di
// kolom warga.rupa; string kosong = semua bawaan.
type Rupa struct {
	Rambut      string `json:"rambut,omitempty"`       // pendek | panjang | kuncir | ikal | botak
	WarnaRambut string `json:"warna_rambut,omitempty"` // #rrggbb
	WarnaCelana string `json:"warna_celana,omitempty"` // #rrggbb
	Kacamata    string `json:"kacamata,omitempty"`     // ya | tidak
	Alis        string `json:"alis,omitempty"`         // tipis | tebal
	// Rumah (29 Nov 2026): cat dinding & atap rumah pemilik (#rrggbb, ""=bawaan).
	// Diatur lewat POST /api/rumah-saya; dipertahankan saat rupa karakter diubah.
	WarnaDinding string `json:"warna_dinding,omitempty"`
	WarnaAtap    string `json:"warna_atap,omitempty"`
}

var (
	rambutSah   = map[string]bool{"pendek": true, "panjang": true, "kuncir": true, "ikal": true, "botak": true}
	kacamataSah = map[string]bool{"ya": true, "tidak": true}
	alisSah     = map[string]bool{"tipis": true, "tebal": true}
	hexRe       = regexp.MustCompile(`^#[0-9a-fA-F]{6}$`)
)

// RupaDari mengurai kolom JSON; nil bila kosong/rusak.
func RupaDari(s string) *Rupa {
	if s == "" {
		return nil
	}
	var r Rupa
	if json.Unmarshal([]byte(s), &r) != nil {
		return nil
	}
	return &r
}

// rupaDariPermintaan memvalidasi objek "rupa" di body JSON. ok=false bila
// ada nilai tidak sah. Mengembalikan JSON tersimpan ("" bila tidak dikirim).
func rupaDariPermintaan(data map[string]any) (simpan string, ada bool, ok bool) {
	mentah, hadir := data["rupa"].(map[string]any)
	if !hadir {
		return "", false, true
	}
	ambil := func(k string) string { v, _ := mentah[k].(string); return v }
	r := Rupa{Rambut: ambil("rambut"), WarnaRambut: ambil("warna_rambut"), WarnaCelana: ambil("warna_celana"),
		Kacamata: ambil("kacamata"), Alis: ambil("alis")}
	if (r.Rambut != "" && !rambutSah[r.Rambut]) ||
		(r.WarnaRambut != "" && !hexRe.MatchString(r.WarnaRambut)) ||
		(r.WarnaCelana != "" && !hexRe.MatchString(r.WarnaCelana)) ||
		(r.Kacamata != "" && !kacamataSah[r.Kacamata]) ||
		(r.Alis != "" && !alisSah[r.Alis]) {
		return "", true, false
	}
	b, _ := json.Marshal(r)
	if string(b) == "{}" {
		return "", true, true
	}
	return string(b), true, true
}

// pertahankanRumah menyalin warna rumah dari rupa lama ke rupa baru (JSON):
// editor karakter tidak mengirim warna rumah, jadi jangan sampai terhapus.
func pertahankanRumah(baru, lama string) string {
	l := RupaDari(lama)
	if l == nil || (l.WarnaDinding == "" && l.WarnaAtap == "") {
		return baru
	}
	b := RupaDari(baru)
	if b == nil {
		b = &Rupa{}
	}
	b.WarnaDinding, b.WarnaAtap = l.WarnaDinding, l.WarnaAtap
	j, _ := json.Marshal(b)
	return string(j)
}

// RumahSaya menangani POST /api/rumah-saya (butuh sesi): mengecat rumah
// sendiri. Body {warna_dinding, warna_atap}: "#rrggbb" atau "" (bawaan).
func (h *Handler) RumahSaya(w http.ResponseWriter, r *http.Request) {
	row := DariHeader(r.Context(), h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Belum masuk")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	dinding, _ := data["warna_dinding"].(string)
	atap, _ := data["warna_atap"].(string)
	if (dinding != "" && !hexRe.MatchString(dinding)) || (atap != "" && !hexRe.MatchString(atap)) {
		galat(w, 400, "Warna tidak valid")
		return
	}
	rp := RupaDari(row.Rupa)
	if rp == nil {
		rp = &Rupa{}
	}
	rp.WarnaDinding, rp.WarnaAtap = dinding, atap
	j, _ := json.Marshal(rp)
	simpan := string(j)
	if simpan == "{}" {
		simpan = ""
	}
	if _, err := h.DB.Pool.Exec(r.Context(), "UPDATE warga SET rupa=$1 WHERE id=$2", simpan, row.ID); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"ok": true, "rupa": RupaDari(simpan)})
}
