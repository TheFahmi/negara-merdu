package dompet

import (
	"crypto/subtle"
	"errors"
	"math"
	"net/http"
	"time"

	"github.com/jackc/pgx/v5"

	"pinarak/internal/warga"
)

// LOWONGAN DARI PEMERINTAH (29 Nov 2026): Pak Presiden (admin) membuka
// tugas khusus — mis. "Bersihkan plaza sebelum upacara" — dengan upah per
// warga dan kuota. Upah dibayar dari KAS PAJAK WARGA (tercatat sebagai
// pengeluaran negatif sumber "lowongan"), jadi pajak warga kembali ke warga.
// Warga mengambil tugas, datang ke lokasi, lalu klaim (sekali per lowongan).

const (
	LowonganUpahMaks  = 50_000
	LowonganKuotaMaks = 200
)

type Lowongan struct {
	ID      int64   `json:"id"`
	Judul   string  `json:"judul"`
	Desk    string  `json:"desk"`
	Upah    int64   `json:"upah"`
	Kuota   int     `json:"kuota"`
	Terisi  int     `json:"terisi"`
	Tempat  string  `json:"tempat"`
	X       float64 `json:"x"`
	Z       float64 `json:"z"`
	Dibuat  string  `json:"dibuat"`
	Diambil bool    `json:"diambil,omitempty"`
}

func (h *Handler) adminSah(r *http.Request) bool {
	return h.AdminToken != "" && subtle.ConstantTimeCompare([]byte(r.Header.Get("X-Admin-Token")), []byte(h.AdminToken)) == 1
}

// DaftarLowongan menangani GET /api/lowongan (publik; bersesi -> tanda diambil).
func (h *Handler) DaftarLowongan(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	var wid int64
	if r.Header.Get("Authorization") != "" {
		if row := warga.DariHeader(ctx, h.DB.Pool, r); row != nil {
			wid = row.ID
		}
	}
	rows, err := h.DB.Pool.Query(ctx, `
		SELECT l.id, l.judul, l.desk, l.upah, l.kuota,
		       (SELECT COUNT(*) FROM klaim_lowongan k WHERE k.lowongan_id = l.id)::int,
		       l.tempat, l.x, l.z, l.dibuat,
		       EXISTS (SELECT 1 FROM klaim_lowongan k WHERE k.lowongan_id = l.id AND k.warga_id = $1)
		FROM lowongan l WHERE l.aktif ORDER BY l.id DESC LIMIT 20`, wid)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer rows.Close()
	daftar := []Lowongan{}
	for rows.Next() {
		var l Lowongan
		if err := rows.Scan(&l.ID, &l.Judul, &l.Desk, &l.Upah, &l.Kuota, &l.Terisi, &l.Tempat, &l.X, &l.Z, &l.Dibuat, &l.Diambil); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		daftar = append(daftar, l)
	}
	if err := rows.Err(); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"lowongan": daftar})
}

// BuatLowongan menangani POST /api/admin/lowongan (X-Admin-Token):
// {judul, desk, upah, kuota, tempat, x, z}.
func (h *Handler) BuatLowongan(w http.ResponseWriter, r *http.Request) {
	if !h.adminSah(r) {
		galat(w, 403, "Token admin tidak sah")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	judul, desk, tempat := potong(strAmbil(data, "judul"), 60), potong(strAmbil(data, "desk"), 200), potong(strAmbil(data, "tempat"), 40)
	upah, kuota := int64(angka(data, "upah")), int(angka(data, "kuota"))
	x, z := angka(data, "x"), angka(data, "z")
	if judul == "" || tempat == "" || upah < 500 || upah > LowonganUpahMaks || kuota < 1 || kuota > LowonganKuotaMaks ||
		math.Abs(x) > 4000 || math.Abs(z) > 3000 {
		galat(w, 400, "Isi judul & tempat; upah Rp500-50.000; kuota 1-200; x/z di dalam kota")
		return
	}
	var id int64
	if err := h.DB.Pool.QueryRow(r.Context(),
		`INSERT INTO lowongan(judul, desk, upah, kuota, tempat, x, z) VALUES($1,$2,$3,$4,$5,$6,$7) RETURNING id`,
		judul, desk, upah, kuota, tempat, x, z).Scan(&id); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 201, map[string]any{"ok": true, "id": id, "anggaran": upah * int64(kuota)})
}

// TutupLowongan menangani POST /api/admin/lowongan/tutup (X-Admin-Token): {id}.
func (h *Handler) TutupLowongan(w http.ResponseWriter, r *http.Request) {
	if !h.adminSah(r) {
		galat(w, 403, "Token admin tidak sah")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	tag, err := h.DB.Pool.Exec(r.Context(), `UPDATE lowongan SET aktif = false WHERE id=$1`, int64(angka(data, "id")))
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"ok": tag.RowsAffected() > 0})
}

// klaimLowongan: aksi dompet {jenis:"lowongan", id}. Satu transaksi:
// kunci baris lowongan, cek aktif/kuota/belum diambil/kas cukup/batas upah
// harian, catat klaim, tambah saldo warga, kurangi Kas Pajak Warga.
func (h *Handler) klaimLowongan(w http.ResponseWriter, r *http.Request, wid int64, id int64, balas func(int64, map[string]any)) {
	ctx := r.Context()
	tx, err := h.DB.Pool.Begin(ctx)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer func() { _ = tx.Rollback(ctx) }()
	var judul string
	var upah int64
	var kuota int
	var aktif bool
	err = tx.QueryRow(ctx, `SELECT judul, upah, kuota, aktif FROM lowongan WHERE id=$1 FOR UPDATE`, id).Scan(&judul, &upah, &kuota, &aktif)
	if errors.Is(err, pgx.ErrNoRows) || (err == nil && !aktif) {
		galat(w, 404, "Lowongan sudah ditutup")
		return
	} else if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var terisi int
	if err := tx.QueryRow(ctx, `SELECT COUNT(*) FROM klaim_lowongan WHERE lowongan_id=$1`, id).Scan(&terisi); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if terisi >= kuota {
		galat(w, 409, "Kuota lowongan sudah penuh")
		return
	}
	var kas int64
	if err := tx.QueryRow(ctx, `SELECT COALESCE(SUM(n),0) FROM kas_warga`).Scan(&kas); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if kas < upah {
		galat(w, 409, "Kas Pajak Warga belum cukup untuk membayar lowongan ini")
		return
	}
	var hariIni int64
	tgl := TanggalWIB(time.Now())
	if err := tx.QueryRow(ctx, `SELECT COALESCE(SUM(n),0) FROM mutasi_dompet WHERE warga_id=$1 AND kategori='upah' AND waktu >= $2`,
		wid, tgl+" 00:00:00").Scan(&hariIni); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if hariIni+upah > BatasUpahHari {
		galat(w, 429, "Upah hari ini sudah mencapai batas Rp 50.000 — lanjut besok")
		return
	}
	tag, err := tx.Exec(ctx, `INSERT INTO klaim_lowongan(lowongan_id, warga_id) VALUES($1,$2) ON CONFLICT DO NOTHING`, id, wid)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if tag.RowsAffected() == 0 {
		galat(w, 409, "Kamu sudah mengerjakan lowongan ini")
		return
	}
	saldo, err := ubah(ctx, tx, wid, upah, "Lowongan pemerintah · "+judul, "upah")
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if _, err := tx.Exec(ctx, `INSERT INTO kas_warga(n, sumber, ket, warga_id, kunci) VALUES($1,'lowongan',$2,$3,'')`, -upah, "Upah lowongan · "+judul, wid); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if err := tx.Commit(ctx); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	balas(saldo, map[string]any{"n": upah, "judul": judul})
}
