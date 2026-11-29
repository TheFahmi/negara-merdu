package dompet

import (
	"context"
	"net/http"
	"time"

	"pinarak/internal/db"
	"pinarak/internal/warga"
)

// PERINGKAT WARGA MINGGUAN (29 Nov 2026): Top 10 per kategori sejak Senin
// 00:00 WIB minggu ini — paling rajin kerja (upah), paling jauh naik bus/KRL
// (km), paling banyak misi harian, paling dermawan (iuran gotong royong).

// AwalMinggu: Senin 00:00 WIB minggu berjalan, "YYYY-MM-DD".
func AwalMinggu(t time.Time) string {
	t = t.In(wib)
	mundur := (int(t.Weekday()) + 6) % 7 // Senin=0 … Minggu=6
	return t.AddDate(0, 0, -mundur).Format("2006-01-02")
}

type BarisPeringkat struct {
	U     string  `json:"u"`
	Nilai float64 `json:"nilai"`
}

type KategoriPeringkat struct {
	Top      []BarisPeringkat `json:"top"`
	Saya     float64          `json:"saya"`
	SayaRank int              `json:"saya_rank"` // 0 = belum ada nilai / tidak bersesi
}

// Tiap kueri menghasilkan (warga_id, nilai) dengan $1 = batas awal minggu
// (waktu "YYYY-MM-DD 00:00:00", atau tanggal "YYYY-MM-DD" untuk misi).
var kueriPeringkat = map[string]struct {
	SQL     string
	PakaiTg bool
}{
	"kerja": {`SELECT warga_id, SUM(n)::float8 AS nilai FROM mutasi_dompet WHERE kategori='upah' AND waktu >= $1 GROUP BY warga_id`, false},
	"km":    {`SELECT warga_id, SUM(km) AS nilai FROM perjalanan_warga WHERE waktu >= $1 GROUP BY warga_id`, false},
	"misi":  {`SELECT warga_id, COUNT(*)::float8 AS nilai FROM klaim_misi WHERE misi <> 'bonus' AND tgl >= $1 GROUP BY warga_id`, true},
	"iuran": {`SELECT warga_id, SUM(n)::float8 AS nilai FROM kas_warga WHERE sumber='iuran' AND waktu >= $1 GROUP BY warga_id`, false},
}

func peringkatSatu(ctx context.Context, q db.Querier, sql, batas string, wid int64) (KategoriPeringkat, error) {
	// RANK() di SQL supaya posisi pemanggil ikut diketahui walau di luar 10 besar
	rows, err := q.Query(ctx, `
		WITH s AS (`+sql+`),
		r AS (SELECT warga_id, nilai, RANK() OVER (ORDER BY nilai DESC) AS rk FROM s)
		SELECT COALESCE(w.username, ''), r.nilai, r.rk::int, r.warga_id = $2
		FROM r LEFT JOIN warga w ON w.id = r.warga_id
		WHERE r.rk <= 10 OR r.warga_id = $2
		ORDER BY r.rk, w.username`, batas, wid)
	if err != nil {
		return KategoriPeringkat{}, err
	}
	defer rows.Close()
	k := KategoriPeringkat{Top: []BarisPeringkat{}}
	for rows.Next() {
		var u string
		var nilai float64
		var rk int
		var saya bool
		if err := rows.Scan(&u, &nilai, &rk, &saya); err != nil {
			return k, err
		}
		if saya {
			k.Saya, k.SayaRank = nilai, rk
		}
		if rk <= 10 && len(k.Top) < 10 && u != "" {
			k.Top = append(k.Top, BarisPeringkat{U: u, Nilai: nilai})
		}
	}
	return k, rows.Err()
}

// Peringkat menangani GET /api/peringkat (publik; bersesi -> posisi sendiri).
func (h *Handler) Peringkat(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	var wid int64
	if r.Header.Get("Authorization") != "" {
		if row := warga.DariHeader(ctx, h.DB.Pool, r); row != nil {
			wid = row.ID
		}
	}
	tgl := AwalMinggu(timeNow())
	hasil := map[string]any{"sejak": tgl}
	for nama, kq := range kueriPeringkat {
		batas := tgl + " 00:00:00"
		if kq.PakaiTg {
			batas = tgl
		}
		k, err := peringkatSatu(ctx, h.DB.Pool, kq.SQL, batas, wid)
		if err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		hasil[nama] = k
	}
	tulisJSON(w, 200, hasil)
}
