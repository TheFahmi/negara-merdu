package dompet

import (
	"bytes"
	"errors"
	"io"
	"net/http"
	"strconv"
	"time"

	"github.com/jackc/pgx/v5"

	"pinarak/internal/warga"
)

// GALERI KOTA (29 Nov 2026): warga mengirim foto jepretan game (JPEG dari
// tombol kamera). Foto TIDAK langsung tampil: status "menunggu" sampai
// admin menyetujui ("tampil") atau menolak ("tolak") — mencegah gambar
// tak pantas di papan galeri plaza. Maks 3 kiriman per warga per hari.

const (
	GaleriMaksByte = 400_000
	GaleriPerHari  = 3
)

type FotoGaleri struct {
	ID     int64  `json:"id"`
	U      string `json:"u"`
	Dibuat string `json:"dibuat"`
	Status string `json:"status,omitempty"`
}

// KirimGaleri menangani POST /api/galeri (butuh sesi; body = JPEG mentah).
func (h *Handler) KirimGaleri(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	row := warga.DariHeader(ctx, h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Belum masuk")
		return
	}
	if r.ContentLength <= 0 || r.ContentLength > GaleriMaksByte {
		galat(w, 413, "Foto maksimal 400 KB")
		return
	}
	data, err := io.ReadAll(io.LimitReader(r.Body, GaleriMaksByte+1))
	if err != nil || len(data) > GaleriMaksByte || !bytes.HasPrefix(data, []byte{0xFF, 0xD8, 0xFF}) {
		galat(w, 400, "Kirim foto JPEG dari tombol kamera")
		return
	}
	tgl := TanggalWIB(time.Now())
	var n int
	if err := h.DB.Pool.QueryRow(ctx, `SELECT COUNT(*) FROM galeri WHERE warga_id=$1 AND dibuat >= $2`, row.ID, tgl+" 00:00:00").Scan(&n); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if n >= GaleriPerHari {
		galat(w, 429, "Maksimal 3 foto per hari — coba lagi besok")
		return
	}
	var id int64
	if err := h.DB.Pool.QueryRow(ctx, `INSERT INTO galeri(warga_id, gambar) VALUES($1,$2) RETURNING id`, row.ID, data).Scan(&id); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 201, map[string]any{"ok": true, "id": id, "status": "menunggu"})
}

func (h *Handler) daftarGaleri(w http.ResponseWriter, r *http.Request, status string, batas int) {
	rows, err := h.DB.Pool.Query(r.Context(), `
		SELECT g.id, COALESCE(w.username,''), g.dibuat, g.status FROM galeri g LEFT JOIN warga w ON w.id = g.warga_id
		WHERE g.status = $1 ORDER BY g.id DESC LIMIT $2`, status, batas)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer rows.Close()
	daftar := []FotoGaleri{}
	for rows.Next() {
		var f FotoGaleri
		if err := rows.Scan(&f.ID, &f.U, &f.Dibuat, &f.Status); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		daftar = append(daftar, f)
	}
	if err := rows.Err(); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"foto": daftar})
}

// DaftarGaleri menangani GET /api/galeri (publik): 24 foto tampil terbaru.
func (h *Handler) DaftarGaleri(w http.ResponseWriter, r *http.Request) {
	h.daftarGaleri(w, r, "tampil", 24)
}

// GaleriMenunggu menangani GET /api/admin/galeri (X-Admin-Token): antrean moderasi.
func (h *Handler) GaleriMenunggu(w http.ResponseWriter, r *http.Request) {
	if !h.adminSah(r) {
		galat(w, 403, "Token admin tidak sah")
		return
	}
	h.daftarGaleri(w, r, "menunggu", 100)
}

// GambarGaleri menangani GET /api/galeri/gambar?id= — JPEG. Foto yang belum
// disetujui hanya bisa diambil dengan X-Admin-Token (untuk moderasi).
func (h *Handler) GambarGaleri(w http.ResponseWriter, r *http.Request) {
	id, _ := strconv.ParseInt(r.URL.Query().Get("id"), 10, 64)
	var data []byte
	var status string
	err := h.DB.Pool.QueryRow(r.Context(), `SELECT gambar, status FROM galeri WHERE id=$1`, id).Scan(&data, &status)
	if errors.Is(err, pgx.ErrNoRows) || (err == nil && status != "tampil" && !h.adminSah(r)) {
		galat(w, 404, "Foto tidak ada")
		return
	} else if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	w.Header().Set("Content-Type", "image/jpeg")
	w.Header().Set("Content-Length", strconv.Itoa(len(data)))
	if status == "tampil" {
		w.Header().Set("Cache-Control", "public, max-age=86400")
	} else {
		w.Header().Set("Cache-Control", "no-store")
	}
	_, _ = w.Write(data)
}

// StatusGaleri menangani POST /api/admin/galeri/status (X-Admin-Token): {id, status: tampil|tolak}.
func (h *Handler) StatusGaleri(w http.ResponseWriter, r *http.Request) {
	if !h.adminSah(r) {
		galat(w, 403, "Token admin tidak sah")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	st := strAmbil(data, "status")
	if st != "tampil" && st != "tolak" {
		galat(w, 400, "Status: tampil atau tolak")
		return
	}
	tag, err := h.DB.Pool.Exec(r.Context(), `UPDATE galeri SET status=$2 WHERE id=$1`, int64(angka(data, "id")), st)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"ok": tag.RowsAffected() > 0})
}
