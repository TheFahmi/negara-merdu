package dompet

import (
	"context"
	"errors"
	"math"
	"net/http"

	"github.com/jackc/pgx/v5"

	"pinarak/internal/db"
	"pinarak/internal/pembangunan"
)

// KAS PAJAK WARGA (29 Nov 2026): pendapatan negara dari aktivitas warga di
// game, dicatat TERPISAH dari Kas Negara IG (like & share). Sumber:
//   - tarif   : seluruh tarif bus & KRL (seperti BUMN transportasi)
//   - ppn     : PPN 11% yang sudah termasuk di harga setiap belanja
//   - iuran   : sumbangan sukarela warga untuk fasilitas tertentu
//   - lowongan: PENGELUARAN (nilai negatif) upah lowongan pemerintah
// Pak Presiden yang memutuskan pemakaiannya untuk pembangunan.

const (
	IuranMin  = 1_000
	IuranMaks = 1_000_000
)

// PPN: bagian PPN 11% dari harga yang sudah termasuk pajak (harga*11/111).
func PPN(harga int64) int64 { return int64(math.Round(float64(harga) * 11 / 111)) }

func catatKas(ctx context.Context, q db.Querier, n int64, sumber, ket string, wid int64, kunci string) error {
	if n <= 0 {
		return nil
	}
	_, err := q.Exec(ctx, `INSERT INTO kas_warga(n, sumber, ket, warga_id, kunci) VALUES($1,$2,$3,$4,$5)`, n, sumber, ket, wid, kunci)
	return err
}

// tap: potong tarif + catat ke kas dalam satu transaksi.
func (h *Handler) tap(ctx context.Context, wid, tarif int64, ket string) (int64, error) {
	tx, err := h.DB.Pool.Begin(ctx)
	if err != nil {
		return 0, err
	}
	defer func() { _ = tx.Rollback(ctx) }()
	saldo, err := ubah(ctx, tx, wid, -tarif, ket, "tarif")
	if err != nil {
		return 0, err
	}
	if err := catatKas(ctx, tx, tarif, "tarif", ket, wid, ""); err != nil {
		return 0, err
	}
	return saldo, tx.Commit(ctx)
}

func (h *Handler) iuran(w http.ResponseWriter, r *http.Request, wid int64, data map[string]any, balas func(int64, map[string]any)) {
	ctx := r.Context()
	kunci := strAmbil(data, "kunci")
	nama, ok := pembangunan.NamaFasilitas(kunci)
	if !ok {
		galat(w, 404, "Fasilitas tidak dikenal")
		return
	}
	var status string
	if err := h.DB.Pool.QueryRow(ctx, "SELECT status FROM pembangunan WHERE kunci=$1", kunci).Scan(&status); err == nil && status == "terbangun" {
		galat(w, 409, nama+" sudah berdiri")
		return
	}
	n := int64(angka(data, "n"))
	if n < IuranMin || n > IuranMaks {
		galat(w, 400, "Iuran antara Rp 1.000 dan Rp 1.000.000")
		return
	}
	tx, err := h.DB.Pool.Begin(ctx)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer func() { _ = tx.Rollback(ctx) }()
	saldo, err := ubah(ctx, tx, wid, -n, "Iuran gotong royong · "+nama, "iuran")
	if errors.Is(err, errSaldoKurang) {
		galat(w, 402, "Saldo Kartu Merdu kurang")
		return
	} else if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if err := catatKas(ctx, tx, n, "iuran", nama, wid, kunci); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if err := tx.Commit(ctx); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var total int64
	_ = h.DB.Pool.QueryRow(ctx, `SELECT COALESCE(SUM(n),0) FROM kas_warga WHERE sumber='iuran' AND kunci=$1`, kunci).Scan(&total)
	balas(saldo, map[string]any{"n": n, "kunci": kunci, "iuran_fasilitas": total})
}

// RingkasanKas: isi GET /api/kas-warga.
type RingkasanKas struct {
	Total      int64            `json:"total"`
	Sumber     map[string]int64 `json:"sumber"`
	Iuran      map[string]int64 `json:"iuran"` // per fasilitas
	Terbaru    []EntriKas       `json:"terbaru"`
	HariIni    int64            `json:"hari_ini"`
	Penyumbang int              `json:"penyumbang"`
}

type EntriKas struct {
	N      int64  `json:"n"`
	Sumber string `json:"sumber"`
	Ket    string `json:"ket"`
	U      string `json:"u,omitempty"` // username: hanya untuk iuran (penyumbang publik)
	Waktu  string `json:"w"`
}

// KasWarga menangani GET /api/kas-warga (publik).
func (h *Handler) KasWarga(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	rk := RingkasanKas{Sumber: map[string]int64{"tarif": 0, "ppn": 0, "iuran": 0, "lowongan": 0}, Iuran: map[string]int64{}, Terbaru: []EntriKas{}}
	rows, err := h.DB.Pool.Query(ctx, `SELECT sumber, kunci, SUM(n) FROM kas_warga GROUP BY sumber, kunci`)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	for rows.Next() {
		var sumber, kunci string
		var n int64
		if err := rows.Scan(&sumber, &kunci, &n); err != nil {
			rows.Close()
			galat(w, 500, "Kesalahan server")
			return
		}
		rk.Sumber[sumber] += n
		rk.Total += n
		if sumber == "iuran" && kunci != "" {
			rk.Iuran[kunci] += n
		}
	}
	rows.Close()
	rows, err = h.DB.Pool.Query(ctx,
		`SELECT k.n, k.sumber, k.ket, CASE WHEN k.sumber='iuran' THEN COALESCE(w.username,'') ELSE '' END, k.waktu
		 FROM kas_warga k LEFT JOIN warga w ON w.id = k.warga_id ORDER BY k.id DESC LIMIT 10`)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	for rows.Next() {
		var e EntriKas
		if err := rows.Scan(&e.N, &e.Sumber, &e.Ket, &e.U, &e.Waktu); err != nil {
			rows.Close()
			galat(w, 500, "Kesalahan server")
			return
		}
		rk.Terbaru = append(rk.Terbaru, e)
	}
	rows.Close()
	tgl := TanggalWIB(timeNow())
	_ = h.DB.Pool.QueryRow(ctx, `SELECT COALESCE(SUM(n),0) FROM kas_warga WHERE waktu >= $1`, tgl+" 00:00:00").Scan(&rk.HariIni)
	err = h.DB.Pool.QueryRow(ctx, `SELECT COUNT(DISTINCT warga_id) FROM kas_warga WHERE sumber='iuran'`).Scan(&rk.Penyumbang)
	if err != nil && !errors.Is(err, pgx.ErrNoRows) {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, rk)
}
