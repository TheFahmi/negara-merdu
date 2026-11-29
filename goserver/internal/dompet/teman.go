package dompet

import (
	"net/http"
	"strings"

	"pinarak/internal/db"
	"pinarak/internal/warga"
)

// TEMAN (29 Nov 2026): daftar teman warga (satu arah, tanpa persetujuan —
// seperti "ikuti"). "saling" = keduanya saling menambahkan. Status online
// & posisi diketahui klien dari siaran multiplayer.

const TemanMaks = 200

type Teman struct {
	U       string `json:"u"`
	Nomor   int    `json:"nomor_rumah"`
	Blok    int    `json:"blok"`
	Kavling int    `json:"kavling"`
	Saling  bool   `json:"saling"`
}

// DaftarTeman menangani GET /api/teman (butuh sesi).
func (h *Handler) DaftarTeman(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	row := warga.DariHeader(ctx, h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Belum masuk")
		return
	}
	rows, err := h.DB.Pool.Query(ctx, `
		SELECT w.username, w.nomor_rumah, w.blok, w.kavling,
		       EXISTS (SELECT 1 FROM teman b WHERE b.warga_id = t.teman_id AND b.teman_id = t.warga_id)
		FROM teman t JOIN warga w ON w.id = t.teman_id
		WHERE t.warga_id = $1 ORDER BY w.username`, row.ID)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer rows.Close()
	daftar := []Teman{}
	for rows.Next() {
		var t Teman
		if err := rows.Scan(&t.U, &t.Nomor, &t.Blok, &t.Kavling, &t.Saling); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		daftar = append(daftar, t)
	}
	if err := rows.Err(); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var pengikut int
	_ = h.DB.Pool.QueryRow(ctx, `SELECT COUNT(*) FROM teman WHERE teman_id=$1`, row.ID).Scan(&pengikut)
	tulisJSON(w, 200, map[string]any{"teman": daftar, "pengikut": pengikut})
}

// UbahTeman menangani POST /api/teman (butuh sesi): {u, tambah: true|false}.
func (h *Handler) UbahTeman(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	row := warga.DariHeader(ctx, h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Belum masuk")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	u := strings.ToLower(strings.TrimPrefix(strings.TrimSpace(strAmbil(data, "u")), "@"))
	lain, err := db.WargaByUsername(ctx, h.DB.Pool, u)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if lain == nil {
		galat(w, 404, "Warga @"+u+" tidak ditemukan")
		return
	}
	if lain.ID == row.ID {
		galat(w, 400, "Itu kamu sendiri")
		return
	}
	tambah, _ := data["tambah"].(bool)
	if tambah {
		var n int
		_ = h.DB.Pool.QueryRow(ctx, `SELECT COUNT(*) FROM teman WHERE warga_id=$1`, row.ID).Scan(&n)
		if n >= TemanMaks {
			galat(w, 409, "Daftar teman sudah penuh (200)")
			return
		}
		_, err = h.DB.Pool.Exec(ctx, `INSERT INTO teman(warga_id, teman_id) VALUES($1,$2) ON CONFLICT DO NOTHING`, row.ID, lain.ID)
	} else {
		_, err = h.DB.Pool.Exec(ctx, `DELETE FROM teman WHERE warga_id=$1 AND teman_id=$2`, row.ID, lain.ID)
	}
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"ok": true, "u": lain.Username, "tambah": tambah})
}
