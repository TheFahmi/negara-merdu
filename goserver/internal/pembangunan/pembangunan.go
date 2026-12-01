// Paket pembangunan: pembangunan bertahap desa — 8 fasilitas baku yang
// mulai sebagai lahan kosong dan berdiri satu per satu lewat keputusan
// admin (token yang sama dengan pemilu), ditambah bangunan hasil voting
// warga (FasilitasVoting) yang berdiri sejak awal tanpa biaya kas.
// Meniru jalur pembangunan server.py.
package pembangunan

import (
	"context"
	"crypto/subtle"
	"net/http"

	"pinarak/internal/db"
	"pinarak/internal/warga"
)

// FasilitasDef: definisi tetap satu fasilitas (peta lahan + biaya kas
// virtual). Blok = bar*80 + kol + 1; peta ini WAJIB sinkron dengan
// FASILITAS_BLOK di public/app.js. Voting/Owner hanya terisi untuk
// bangunan hasil voting warga (FasilitasVoting).
type FasilitasDef struct {
	Kunci  string
	Nama   string
	Biaya  int
	Kol    int
	Bar    int
	Voting bool
	Owner  string
}

// Fasilitas: urutan tampil = biaya termurah dulu (sama seperti server.py).
var Fasilitas = []FasilitasDef{
	{Kunci: "taman", Nama: "Taman Desa", Biaya: 5_000_000, Kol: 38, Bar: 23},                     // Blok 1879 (dipindah dari 1637 ke barat Blok 1880 — perintah Fahmi 2026-11-22, blok lama dinilai terlalu jauh dari keramaian)
	{Kunci: "lapangan", Nama: "Lapangan Bola", Biaya: 8_000_000, Kol: 20, Bar: 36},               // Blok 2901
	{Kunci: "perpustakaan", Nama: "Perpustakaan Desa", Biaya: 12_000_000, Kol: 12, Bar: 12},      // Blok 973
	{Kunci: "balai_warga", Nama: "Balai Warga", Biaya: 15_000_000, Kol: 68, Bar: 12},             // Blok 1029
	{Kunci: "sekolah", Nama: "Sekolah Dasar", Biaya: 20_000_000, Kol: 52, Bar: 20},               // Blok 1653
	{Kunci: "puskesmas", Nama: "Puskesmas", Biaya: 25_000_000, Kol: 60, Bar: 36},                 // Blok 2941
	{Kunci: "pasar", Nama: "Pasar Desa", Biaya: 30_000_000, Kol: 28, Bar: 28},                    // Blok 2269
	{Kunci: "koperasi", Nama: "Koperasi Desa Merah Putih", Biaya: 32_000_000, Kol: 36, Bar: 12},  // Blok 997 (Kopdes: sembako, simpan pinjam, apotek desa)
	{Kunci: "dapur_mbg", Nama: "Dapur MBG (SPPG)", Biaya: 35_000_000, Kol: 44, Bar: 12},          // Blok 1005 (dapur Makan Bergizi Gratis, lahan berkala utara pusat)
	{Kunci: "masjid", Nama: "Masjid", Biaya: 40_000_000, Kol: 44, Bar: 28},                       // Blok 2285
	{Kunci: "apartemen", Nama: "Apartemen Merdu Residence", Biaya: 50_000_000, Kol: 39, Bar: 26}, // Blok 2120 (perintah Fahmi 2026-11-22: apartemen dipasang sebagai rencana pembangunan di selatan plaza)
	{Kunci: "mall", Nama: "Merdu Mall", Biaya: 100_000_000, Kol: 36, Bar: 36},                    // Blok 2917 (mall megah ber-interior, lahan berkala selatan pusat)
}

// FasilitasVoting: bangunan di luar 8 fasilitas baku, hasil voting
// usulan warga di komentar Instagram (pemenang diputuskan Fahmi).
// Berdiri sejak awal dan TANPA biaya Kas Negara (kas tidak dipotong).
// Toko Pancing: usulan @drennvanzz_ (warga #5), pemenang voting warga
// Episode 2–3, dibangun atas perintah Fahmi 2026-11-22. Awalnya di
// Blok 2917 (selatan blok danau), lalu DIPINDAH ke Blok 1882 (kol 41,
// bar 23) — tepat di timur Blok 1881 yang sedang terisi warga — atas
// laporan Fahmi 2026-11-22 bahwa blok lama terlalu jauh dari keramaian.
// Warteg Bahari: usulan warga "Warteg & Sekolah" di video usulan
// terbanyak (30 Nov 2026) yang memimpin voting like; dibangun atas
// perintah Fahmi 2026-12-01 (yang dipasang Warteg-nya saja — model
// Sekolah belum ada). Blok 1883 (kol 42, bar 23): sebaris dengan Taman
// 1879 & Toko Pancing 1882 di timur cluster warga 1880/1881, masih
// kosong saat ditetapkan (warga baru terisi s/d Blok 2121). Username
// pengusul tidak terbaca dari konektor Instagram, jadi Owner diisi
// penanda jujur "usulan warga", BUKAN username karangan.
// Warung Madura: usulan PERTAMA di video usulan terbanyak (komentar
// Agam Rizky: "bang aku mau jadi penjual warung Madura"). Model GLB-nya
// dibuat lebih dulu atas perintah Fahmi, lalu dipasang atas perintah
// Fahmi 2026-12-01 "Madura dan warteg 1 blok": BERBAGI Blok 1883
// (kol 42, bar 23) dengan Warteg Bahari — dua warung berdampingan
// dalam satu blok fasilitas; penempatan visual di dalam blok diatur
// klien per kunci (madura di sisi timur blok). Owner diisi nama
// "Agam Rizky" (nama tampilan IG "agam rizky pujiannabih"; username
// IG-nya tidak terbaca dari konektor — TIDAK dikarang).
var FasilitasVoting = []FasilitasDef{
	{Kunci: "toko_pancing", Nama: "Toko Pancing", Biaya: 0, Kol: 41, Bar: 23, Voting: true, Owner: "@drennvanzz_"}, // Blok 1882
	{Kunci: "warteg", Nama: "Warteg Bahari", Biaya: 0, Kol: 42, Bar: 23, Voting: true, Owner: "usulan warga"},       // Blok 1883
	{Kunci: "warung_madura", Nama: "Warung Madura", Biaya: 0, Kol: 42, Bar: 23, Voting: true, Owner: "Agam Rizky"},  // Blok 1883 (berbagi blok dengan warteg)
}

// SemuaFasilitas: 8 fasilitas baku diikuti bangunan voting.
func SemuaFasilitas() []FasilitasDef {
	semua := make([]FasilitasDef, 0, len(Fasilitas)+len(FasilitasVoting))
	semua = append(semua, Fasilitas...)
	semua = append(semua, FasilitasVoting...)
	return semua
}

var perKunci = func() map[string]FasilitasDef {
	m := make(map[string]FasilitasDef, len(Fasilitas)+len(FasilitasVoting))
	for _, f := range SemuaFasilitas() {
		m[f.Kunci] = f
	}
	return m
}()

// Item: satu fasilitas + statusnya untuk API publik.
type Item struct {
	Kunci        string  `json:"kunci"`
	Nama         string  `json:"nama"`
	Biaya        int     `json:"biaya"`
	Kol          int     `json:"kol"`
	Bar          int     `json:"bar"`
	Blok         int     `json:"blok"`
	Status       string  `json:"status"`
	DibangunPada *string `json:"dibangun_pada"`
	Voting       bool    `json:"voting,omitempty"`
	Owner        string  `json:"owner,omitempty"`
	Dukungan     int     `json:"dukungan"`           // jumlah warga yang mendukung
	Didukung     bool    `json:"didukung,omitempty"` // pemanggil (bersesi) sudah mendukung
}

// Seed mengisi tabel pembangunan dari definisi (idempoten). Definisi
// adalah sumber kebenaran lokasi: pada konflik, nama/biaya/kol/bar
// diselaraskan dari definisi (memungkinkan pemindahan blok fasilitas
// lewat deploy), tetapi status & tanggal bangun yang sudah ada TIDAK
// ditimpa. Dipanggil saat start.
// Bangunan voting dimasukkan langsung berstatus terbangun bertanggal
// hari ini (berdiri sejak awal atas keputusan Fahmi).
func Seed(ctx context.Context, s *db.Store) error {
	for _, f := range SemuaFasilitas() {
		if f.Voting {
			if _, err := s.Pool.Exec(ctx,
				`INSERT INTO pembangunan(kunci, nama, biaya, kol, bar, status, dibangun_pada)
				 VALUES($1,$2,$3,$4,$5,'terbangun',$6)
				 ON CONFLICT (kunci) DO UPDATE SET nama=EXCLUDED.nama, biaya=EXCLUDED.biaya, kol=EXCLUDED.kol, bar=EXCLUDED.bar`,
				f.Kunci, f.Nama, f.Biaya, f.Kol, f.Bar, db.SekarangLokalStr()); err != nil {
				return err
			}
			continue
		}
		if _, err := s.Pool.Exec(ctx,
			`INSERT INTO pembangunan(kunci, nama, biaya, kol, bar)
			 VALUES($1,$2,$3,$4,$5)
			 ON CONFLICT (kunci) DO UPDATE SET nama=EXCLUDED.nama, biaya=EXCLUDED.biaya, kol=EXCLUDED.kol, bar=EXCLUDED.bar`,
			f.Kunci, f.Nama, f.Biaya, f.Kol, f.Bar); err != nil {
			return err
		}
	}
	return nil
}

// DaftarStatus: semua fasilitas + statusnya (urut definisi).
func DaftarStatus(ctx context.Context, q db.Querier) ([]Item, error) {
	rows, err := q.Query(ctx, "SELECT kunci, status, dibangun_pada FROM pembangunan")
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	type st struct {
		status string
		pada   *string
	}
	peta := make(map[string]st)
	for rows.Next() {
		var k, s string
		var p *string
		if err := rows.Scan(&k, &s, &p); err != nil {
			return nil, err
		}
		peta[k] = st{s, p}
	}
	if err := rows.Err(); err != nil {
		return nil, err
	}
	hasil := make([]Item, 0, len(Fasilitas)+len(FasilitasVoting))
	for _, f := range SemuaFasilitas() {
		it := Item{
			Kunci: f.Kunci, Nama: f.Nama, Biaya: f.Biaya, Kol: f.Kol, Bar: f.Bar,
			Blok:   f.Bar*db.BlokKolom + f.Kol + 1,
			Status: "belum",
			Voting: f.Voting, Owner: f.Owner,
		}
		if s, ok := peta[f.Kunci]; ok {
			if s.status == "terbangun" {
				it.Status = "terbangun"
			}
			it.DibangunPada = s.pada
		}
		hasil = append(hasil, it)
	}
	return hasil, nil
}

// Handler: endpoint pembangunan.
type Handler struct {
	DB         *db.Store
	AdminToken string
}

func (h *Handler) adminSah(r *http.Request) bool {
	if h.AdminToken == "" {
		return false
	}
	return subtle.ConstantTimeCompare(
		[]byte(r.Header.Get("X-Admin-Token")), []byte(h.AdminToken)) == 1
}

// isiDukungan mengisi jumlah dukungan tiap fasilitas (+ tanda didukung
// bila wargaID > 0).
func isiDukungan(ctx context.Context, q db.Querier, daftar []Item, wargaID int64) error {
	rows, err := q.Query(ctx, "SELECT kunci, COUNT(*), BOOL_OR(warga_id = $1) FROM dukungan_pembangunan GROUP BY kunci", wargaID)
	if err != nil {
		return err
	}
	defer rows.Close()
	jml := map[string]int{}
	saya := map[string]bool{}
	for rows.Next() {
		var k string
		var n int
		var b bool
		if err := rows.Scan(&k, &n, &b); err != nil {
			return err
		}
		jml[k], saya[k] = n, b
	}
	if err := rows.Err(); err != nil {
		return err
	}
	for i := range daftar {
		daftar[i].Dukungan = jml[daftar[i].Kunci]
		daftar[i].Didukung = saya[daftar[i].Kunci]
	}
	return nil
}

// Daftar menangani GET /api/pembangunan (publik; bersesi -> tanda didukung).
func (h *Handler) Daftar(w http.ResponseWriter, r *http.Request) {
	daftar, err := DaftarStatus(r.Context(), h.DB.Pool)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var wid int64
	if r.Header.Get("Authorization") != "" {
		if row := warga.DariHeader(r.Context(), h.DB.Pool, r); row != nil {
			wid = row.ID
		}
	}
	if err := isiDukungan(r.Context(), h.DB.Pool, daftar, wid); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	n := 0
	for _, f := range daftar {
		if f.Status == "terbangun" {
			n++
		}
	}
	tulisJSON(w, 200, map[string]any{
		"fasilitas": daftar, "terbangun": n, "total": len(daftar),
	})
}

// Bangun menangani POST /api/admin/pembangunan/bangun.
func (h *Handler) Bangun(w http.ResponseWriter, r *http.Request) {
	if !h.adminSah(r) {
		galat(w, 403, "Token admin tidak sah")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	kunci := strAmbil(data, "kunci")
	f, ok := perKunci[kunci]
	if !ok {
		galat(w, 404, "Fasilitas tidak dikenal")
		return
	}
	ctx := r.Context()
	var status string
	err := h.DB.Pool.QueryRow(ctx,
		"SELECT status FROM pembangunan WHERE kunci=$1", kunci).Scan(&status)
	if err == nil && status == "terbangun" {
		galat(w, 409, f.Nama+" sudah berdiri")
		return
	}
	sekarang := db.SekarangLokalStr()
	if _, err := h.DB.Pool.Exec(ctx,
		"UPDATE pembangunan SET status='terbangun', dibangun_pada=$1 WHERE kunci=$2",
		sekarang, kunci); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 201, map[string]any{
		"ok": true, "kunci": kunci, "nama": f.Nama, "dibangun_pada": sekarang,
	})
}

// Dukung menangani POST /api/pembangunan/dukung (butuh sesi): body
// {kunci, dukung: true|false}. Hanya fasilitas yang belum berdiri dan
// bukan bangunan voting. Mengembalikan jumlah dukungan terbaru.
func (h *Handler) Dukung(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	row := warga.DariHeader(ctx, h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Masuk dulu pakai Kartu Warga Negara untuk mendukung")
		return
	}
	data := bacaJSON(r)
	if data == nil {
		galat(w, 400, "Data tidak valid")
		return
	}
	kunci := strAmbil(data, "kunci")
	f, ok := perKunci[kunci]
	if !ok || f.Voting {
		galat(w, 404, "Fasilitas tidak dikenal")
		return
	}
	var status string
	if err := h.DB.Pool.QueryRow(ctx, "SELECT status FROM pembangunan WHERE kunci=$1", kunci).Scan(&status); err == nil && status == "terbangun" {
		galat(w, 409, f.Nama+" sudah berdiri")
		return
	}
	dukung, _ := data["dukung"].(bool)
	var err error
	if dukung {
		_, err = h.DB.Pool.Exec(ctx, "INSERT INTO dukungan_pembangunan(kunci, warga_id) VALUES($1,$2) ON CONFLICT DO NOTHING", kunci, row.ID)
	} else {
		_, err = h.DB.Pool.Exec(ctx, "DELETE FROM dukungan_pembangunan WHERE kunci=$1 AND warga_id=$2", kunci, row.ID)
	}
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var n int
	_ = h.DB.Pool.QueryRow(ctx, "SELECT COUNT(*) FROM dukungan_pembangunan WHERE kunci=$1", kunci).Scan(&n)
	tulisJSON(w, 200, map[string]any{"ok": true, "kunci": kunci, "dukungan": n, "didukung": dukung})
}

// NamaFasilitas: nama fasilitas baku (bukan bangunan voting) untuk kunci.
func NamaFasilitas(kunci string) (string, bool) {
	f, ok := perKunci[kunci]
	if !ok || f.Voting {
		return "", false
	}
	return f.Nama, true
}
