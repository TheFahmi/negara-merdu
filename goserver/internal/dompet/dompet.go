// Paket dompet: Dompet Warga di server (29 Nov 2026) — saldo Kartu Merdu,
// mutasi, riwayat perjalanan, klaim misi harian, upah pekerjaan, belanja.
//
// Prinsip anti-curang: klien TIDAK pernah mengirim jumlah uang. Klien
// mengirim jenis aksi ("tap bus", "upah kurir", "klaim misi hub", "beli
// es teh"); server yang menentukan nominal dari tabel di sini, membatasi
// frekuensi (jeda minimum per jenis upah) dan batas harian, lalu mencatat
// semuanya di tabel mutasi_dompet. Kemajuan misi dihitung di klien (itu
// permainan), tetapi tiap misi hanya bisa diklaim sekali per hari dan
// hanya bila memang termasuk 3 misi hari itu (dihitung ulang di server
// dengan algoritma yang sama persis dengan web/game/misi.js).
package dompet

import (
	"context"
	"crypto/rand"
	"errors"
	"math"
	"net/http"
	"strings"
	"sync"
	"time"
	"unicode/utf8"

	"github.com/jackc/pgx/v5"

	"pinarak/internal/db"
	"pinarak/internal/warga"
)

const (
	// Skala ekonomi (29 Nov 2026, disepakati Diah): sebanding dengan Kas
	// Negara IG (±Rp200rb/hari dari like Rp10rb & share Rp1jt; 12 fasilitas
	// total Rp372jt). Warga yang main penuh ±Rp60rb/hari.
	SaldoAwal     = 25_000
	BatasUpahHari = 50_000 // upah pekerjaan maksimum per warga per hari
	riwayatMaks   = 20
)

// Tarif kendaraan.
var Tarif = map[string]int64{"bus": 3_500, "kereta": 3_000}

// Upah: nominal & jeda minimum (detik) antar-klaim per jenis.
type upahDef struct {
	N    int64
	Jeda float64
	Ket  string
}

var Upah = map[string]upahDef{
	"kurir":         {5_000, 20, "Kurir · antar paket"},
	"kurir_cepat":   {6_000, 20, "Kurir · antar paket (cepat)"},
	"sampah":        {500, 1, "Kebersihan · kantong sampah"},
	"bersih_bonus":  {2_000, 30, "Kebersihan · plaza bersih"},
	"kondektur":     {1_000, 15, "Kondektur · layani penumpang"},
	"pemandu":       {2_000, 20, "Pemandu · tiba di tujuan"},
	"pemandu_bonus": {2_000, 60, "Pemandu · tur selesai"},
}

// MisiDaftar: URUTAN & id WAJIB sama dengan DAFTAR di web/game/misi.js
// (pemilihan 3 misi harian memakai indeks daftar ini).
var MisiDaftar = []struct {
	ID     string
	Hadiah int64
}{
	{"bus2", 2_000}, {"krl1", 2_000}, {"hub", 3_000}, {"utara", 4_000}, {"pasar", 3_000},
	{"jalan1", 2_000}, {"jalan3", 4_000}, {"jauh", 4_000}, {"mall", 2_000}, {"istana", 2_000},
	{"tamu", 3_000}, {"acara", 5_000}, {"kerja", 3_000}, {"foto", 2_000}, {"sapa", 2_000},
}

const BonusMisi = 5_000

var wib = time.FixedZone("WIB", 7*3600)

// TanggalWIB: "YYYY-MM-DD" hari ini di WIB.
func TanggalWIB(t time.Time) string { return t.In(wib).Format("2006-01-02") }

// MisiHari: 3 id misi untuk tanggal tgl — port persis misiHari() di misi.js
// (FNV-1a 32-bit + pengaduk Math.imul; semua aritmetika uint32).
func MisiHari(tgl string) []string {
	h := uint32(2166136261)
	for _, c := range []byte("merdu" + tgl) {
		h ^= uint32(c)
		h *= 16777619
	}
	pool := make([]string, len(MisiDaftar))
	for i, m := range MisiDaftar {
		pool[i] = m.ID
	}
	hasil := make([]string, 0, 3)
	for len(hasil) < 3 {
		h = (h ^ (h >> 15)) * 2246822507
		i := int(h % uint32(len(pool)))
		hasil = append(hasil, pool[i])
		pool = append(pool[:i], pool[i+1:]...)
	}
	return hasil
}

func hadiahMisi(id string) int64 {
	for _, m := range MisiDaftar {
		if m.ID == id {
			return m.Hadiah
		}
	}
	return 0
}

// Handler: endpoint dompet.
type Handler struct {
	DB         *db.Store
	AdminToken string // untuk endpoint admin lowongan

	mu       sync.Mutex
	upahLalu map[string]time.Time // "wargaID|jenis" -> klaim terakhir
}

func nomorKartu() string {
	b := make([]byte, 12)
	_, _ = rand.Read(b)
	s := []byte("6032")
	for _, x := range b {
		s = append(s, '0'+x%10)
	}
	return string(s)
}

// pastikan membuat baris dompet (saldo awal) bila belum ada.
func pastikan(ctx context.Context, q db.Querier, wid int64) error {
	tag, err := q.Exec(ctx,
		`INSERT INTO dompet(warga_id, saldo, nomor) VALUES($1,$2,$3) ON CONFLICT (warga_id) DO NOTHING`,
		wid, SaldoAwal, nomorKartu())
	if err != nil {
		return err
	}
	if tag.RowsAffected() > 0 {
		_, err = q.Exec(ctx, `INSERT INTO mutasi_dompet(warga_id, n, ket, kategori) VALUES($1,$2,$3,'awal')`,
			wid, SaldoAwal, "Saldo awal dari Pemerintah Negara Merdu")
	}
	return err
}

var errSaldoKurang = errors.New("saldo kurang")

// ubah menambah/mengurangi saldo secara atomik (tidak boleh minus) + mutasi.
func ubah(ctx context.Context, q db.Querier, wid, n int64, ket, kategori string) (int64, error) {
	var saldo int64
	err := q.QueryRow(ctx,
		`UPDATE dompet SET saldo = saldo + $2 WHERE warga_id=$1 AND saldo + $2 >= 0 RETURNING saldo`,
		wid, n).Scan(&saldo)
	if err != nil {
		if errors.Is(err, pgx.ErrNoRows) {
			return 0, errSaldoKurang
		}
		return 0, err
	}
	if _, err := q.Exec(ctx, `INSERT INTO mutasi_dompet(warga_id, n, ket, kategori) VALUES($1,$2,$3,$4)`,
		wid, n, ket, kategori); err != nil {
		return 0, err
	}
	return saldo, nil
}

// Ringkasan: isi dompet untuk klien.
type Ringkasan struct {
	Saldo      int64        `json:"saldo"`
	Nomor      string       `json:"nomor"`
	Perjalanan int          `json:"perjalanan"`
	Km         float64      `json:"km"`
	Mutasi     []Mutasi     `json:"mutasi"`
	Riwayat    []Perjalanan `json:"riwayat"`
	Tgl        string       `json:"tgl"`
	MisiHari   []string     `json:"misi_hari"`
	Klaim      []string     `json:"klaim"`
	UpahHari   int64        `json:"upah_hari"`
	Tas        []BarangTas  `json:"tas"`
}

type Mutasi struct {
	N     int64  `json:"n"`
	Ket   string `json:"ket"`
	Waktu string `json:"w"`
}

type Perjalanan struct {
	Jenis  string  `json:"jenis"`
	Asal   string  `json:"asal"`
	Tujuan string  `json:"tujuan"`
	Km     float64 `json:"km"`
	Mnt    float64 `json:"mnt"`
	Waktu  string  `json:"w"`
}

func ringkasan(ctx context.Context, q db.Querier, wid int64) (*Ringkasan, error) {
	r := &Ringkasan{Mutasi: []Mutasi{}, Riwayat: []Perjalanan{}, Klaim: []string{}, Tas: []BarangTas{}}
	if err := q.QueryRow(ctx, `SELECT saldo, nomor FROM dompet WHERE warga_id=$1`, wid).Scan(&r.Saldo, &r.Nomor); err != nil {
		return nil, err
	}
	if err := q.QueryRow(ctx, `SELECT COUNT(*), COALESCE(SUM(km),0) FROM perjalanan_warga WHERE warga_id=$1`, wid).Scan(&r.Perjalanan, &r.Km); err != nil {
		return nil, err
	}
	rows, err := q.Query(ctx, `SELECT n, ket, waktu FROM mutasi_dompet WHERE warga_id=$1 ORDER BY id DESC LIMIT $2`, wid, riwayatMaks)
	if err != nil {
		return nil, err
	}
	for rows.Next() {
		var m Mutasi
		if err := rows.Scan(&m.N, &m.Ket, &m.Waktu); err != nil {
			rows.Close()
			return nil, err
		}
		r.Mutasi = append(r.Mutasi, m)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return nil, err
	}
	rows, err = q.Query(ctx, `SELECT jenis, asal, tujuan, km, mnt, waktu FROM perjalanan_warga WHERE warga_id=$1 ORDER BY id DESC LIMIT $2`, wid, riwayatMaks)
	if err != nil {
		return nil, err
	}
	for rows.Next() {
		var p Perjalanan
		if err := rows.Scan(&p.Jenis, &p.Asal, &p.Tujuan, &p.Km, &p.Mnt, &p.Waktu); err != nil {
			rows.Close()
			return nil, err
		}
		r.Riwayat = append(r.Riwayat, p)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return nil, err
	}
	r.Tgl = TanggalWIB(time.Now())
	r.MisiHari = MisiHari(r.Tgl)
	rows, err = q.Query(ctx, `SELECT misi FROM klaim_misi WHERE warga_id=$1 AND tgl=$2`, wid, r.Tgl)
	if err != nil {
		return nil, err
	}
	for rows.Next() {
		var id string
		if err := rows.Scan(&id); err != nil {
			rows.Close()
			return nil, err
		}
		r.Klaim = append(r.Klaim, id)
	}
	rows.Close()
	if err := rows.Err(); err != nil {
		return nil, err
	}
	if err := q.QueryRow(ctx,
		`SELECT COALESCE(SUM(n),0) FROM mutasi_dompet WHERE warga_id=$1 AND kategori='upah' AND waktu >= $2`,
		wid, r.Tgl+" 00:00:00").Scan(&r.UpahHari); err != nil {
		return nil, err
	}
	tas, err := isiTas(ctx, q, wid)
	if err != nil {
		return nil, err
	}
	r.Tas = tas
	return r, nil
}

// Ambil menangani GET /api/dompet (butuh sesi).
func (h *Handler) Ambil(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	row := warga.DariHeader(ctx, h.DB.Pool, r)
	if row == nil {
		galat(w, 401, "Belum masuk")
		return
	}
	if err := pastikan(ctx, h.DB.Pool, row.ID); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	rk, err := ringkasan(ctx, h.DB.Pool, row.ID)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, rk)
}

func potong(s string, n int) string {
	s = strings.TrimSpace(s)
	if utf8.RuneCountInString(s) <= n {
		return s
	}
	return string([]rune(s)[:n])
}

// Aksi menangani POST /api/dompet/aksi (butuh sesi). Body {jenis, ...}:
//
//	tap      {kendaraan: bus|kereta, asal}        -> potong tarif
//	turun    {kendaraan, asal, tujuan, km, mnt}   -> catat perjalanan
//	upah     {kerja: <jenis Upah>, ket?}          -> bayar upah (jeda & batas harian)
//	misi     {id}                                 -> klaim hadiah misi hari ini (+bonus 3/3)
//	beli     {barang}                             -> belanja (lihat belanja.go)
//	pakai    {barang}                             -> pakai/makan barang di tas
//	iuran    {kunci, n}                           -> sumbang saldo ke fasilitas (Kas Pajak Warga)
//	lowongan {id}                                 -> klaim upah lowongan pemerintah (dibayar Kas Pajak Warga)
//
// Balasan: {ok, saldo, pesan?, ...} atau galat 4xx berpesan untuk pemain.
func (h *Handler) Aksi(w http.ResponseWriter, r *http.Request) {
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
	if err := pastikan(ctx, h.DB.Pool, row.ID); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	wid := row.ID
	jenis := strAmbil(data, "jenis")
	balas := func(saldo int64, tambahan map[string]any) {
		out := map[string]any{"ok": true, "saldo": saldo}
		for k, v := range tambahan {
			out[k] = v
		}
		tulisJSON(w, 200, out)
	}
	switch jenis {
	case "tap":
		k := strAmbil(data, "kendaraan")
		tarif, ok := Tarif[k]
		if !ok {
			galat(w, 400, "Kendaraan tidak dikenal")
			return
		}
		nama := map[string]string{"bus": "Trans Merdu", "kereta": "KRL Merdu"}[k]
		saldo, err := h.tap(ctx, wid, tarif, "Tap "+nama+" · "+potong(strAmbil(data, "asal"), 40)) // tarif -> Kas Pajak Warga
		if errors.Is(err, errSaldoKurang) {
			galat(w, 402, "Saldo Kartu Merdu kurang")
			return
		} else if err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		balas(saldo, map[string]any{"tarif": tarif})
	case "turun":
		k := strAmbil(data, "kendaraan")
		if _, ok := Tarif[k]; !ok {
			galat(w, 400, "Kendaraan tidak dikenal")
			return
		}
		km := math.Max(0, math.Min(40, angka(data, "km")))
		mnt := math.Max(0, math.Min(180, angka(data, "mnt")))
		if _, err := h.DB.Pool.Exec(ctx,
			`INSERT INTO perjalanan_warga(warga_id, jenis, asal, tujuan, km, mnt) VALUES($1,$2,$3,$4,$5,$6)`,
			wid, k, potong(strAmbil(data, "asal"), 40), potong(strAmbil(data, "tujuan"), 40), km, mnt); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		var saldo int64
		_ = h.DB.Pool.QueryRow(ctx, `SELECT saldo FROM dompet WHERE warga_id=$1`, wid).Scan(&saldo)
		balas(saldo, nil)
	case "upah":
		h.upah(w, r, wid, data, balas)
	case "misi":
		h.klaimMisi(w, r, wid, strAmbil(data, "id"), balas)
	case "beli":
		h.beli(w, r, wid, strAmbil(data, "barang"), balas)
	case "pakai":
		h.pakai(w, r, wid, strAmbil(data, "barang"), balas)
	case "iuran":
		h.iuran(w, r, wid, data, balas)
	case "lowongan":
		h.klaimLowongan(w, r, wid, int64(angka(data, "id")), balas)
	default:
		galat(w, 400, "Aksi tidak dikenal")
	}
}

func (h *Handler) bolehUpah(wid int64, jenis string, jeda float64) bool {
	h.mu.Lock()
	defer h.mu.Unlock()
	if h.upahLalu == nil {
		h.upahLalu = map[string]time.Time{}
	}
	k := strings.Join([]string{itoa(wid), jenis}, "|")
	kini := time.Now()
	if t, ada := h.upahLalu[k]; ada && kini.Sub(t).Seconds() < jeda {
		return false
	}
	h.upahLalu[k] = kini
	return true
}

func (h *Handler) upah(w http.ResponseWriter, r *http.Request, wid int64, data map[string]any, balas func(int64, map[string]any)) {
	ctx := r.Context()
	jenis := strAmbil(data, "kerja")
	def, ok := Upah[jenis]
	if !ok {
		galat(w, 400, "Pekerjaan tidak dikenal")
		return
	}
	var hariIni int64
	tgl := TanggalWIB(time.Now())
	if err := h.DB.Pool.QueryRow(ctx,
		`SELECT COALESCE(SUM(n),0) FROM mutasi_dompet WHERE warga_id=$1 AND kategori='upah' AND waktu >= $2`,
		wid, tgl+" 00:00:00").Scan(&hariIni); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if hariIni+def.N > BatasUpahHari {
		galat(w, 429, "Upah hari ini sudah mencapai batas Rp 50.000 — istirahat dulu, lanjut besok")
		return
	}
	if !h.bolehUpah(wid, jenis, def.Jeda) {
		galat(w, 429, "Terlalu cepat — selesaikan tugasnya dulu")
		return
	}
	ket := def.Ket
	if s := potong(strAmbil(data, "ket"), 40); s != "" {
		ket = def.Ket + " · " + s
	}
	saldo, err := ubah(ctx, h.DB.Pool, wid, def.N, ket, "upah")
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	balas(saldo, map[string]any{"n": def.N, "upah_hari": hariIni + def.N})
}

func (h *Handler) klaimMisi(w http.ResponseWriter, r *http.Request, wid int64, id string, balas func(int64, map[string]any)) {
	ctx := r.Context()
	tgl := TanggalWIB(time.Now())
	hari := MisiHari(tgl)
	ada := false
	for _, x := range hari {
		if x == id {
			ada = true
		}
	}
	if !ada {
		galat(w, 400, "Misi itu bukan misi hari ini")
		return
	}
	tag, err := h.DB.Pool.Exec(ctx,
		`INSERT INTO klaim_misi(warga_id, tgl, misi) VALUES($1,$2,$3) ON CONFLICT DO NOTHING`, wid, tgl, id)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if tag.RowsAffected() == 0 {
		galat(w, 409, "Hadiah misi ini sudah diambil")
		return
	}
	saldo, err := ubah(ctx, h.DB.Pool, wid, hadiahMisi(id), "Hadiah misi harian", "misi")
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	bonus := false
	var n int
	if err := h.DB.Pool.QueryRow(ctx,
		`SELECT COUNT(*) FROM klaim_misi WHERE warga_id=$1 AND tgl=$2 AND misi <> 'bonus'`, wid, tgl).Scan(&n); err == nil && n >= 3 {
		tag, err := h.DB.Pool.Exec(ctx,
			`INSERT INTO klaim_misi(warga_id, tgl, misi) VALUES($1,$2,'bonus') ON CONFLICT DO NOTHING`, wid, tgl)
		if err == nil && tag.RowsAffected() > 0 {
			if s, err := ubah(ctx, h.DB.Pool, wid, BonusMisi, "Bonus 3 misi harian", "misi"); err == nil {
				saldo, bonus = s, true
			}
		}
	}
	balas(saldo, map[string]any{"n": hadiahMisi(id), "bonus": bonus})
}

// timeNow: titik tunggal jam (memudahkan uji).
var timeNow = time.Now
