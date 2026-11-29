package dompet

import (
	"context"
	"errors"
	"net/http"

	"github.com/jackc/pgx/v5"

	"pinarak/internal/db"
)

// Barang: katalog belanja. Harga ditentukan server; klien hanya mengirim id.
// WAJIB sinkron dengan KATALOG di web/game/belanja.js (nama & ikon di sana).
type Barang struct {
	ID       string `json:"id"`
	Nama     string `json:"nama"`
	Harga    int64  `json:"harga"`
	Kategori string `json:"kategori"` // makanan | sembako | tiket | perabot | kendaraan
	Maks     int    `json:"maks"`     // jumlah maksimum di tas
	Habis    bool   `json:"habis"`    // habis dipakai (makanan, tiket)
}

var Katalog = []Barang{
	// kaki lima plaza
	{"es_teh", "Es Teh Manis", 3_000, "makanan", 10, true},
	{"kopi", "Kopi Tubruk", 5_000, "makanan", 10, true},
	{"bakso", "Bakso Urat", 12_000, "makanan", 10, true},
	{"sate", "Sate Ayam", 15_000, "makanan", 10, true},
	{"martabak", "Martabak Manis", 18_000, "makanan", 10, true},
	// pasar & koperasi
	{"beras", "Beras 5 kg", 14_000, "sembako", 20, false},
	{"telur", "Telur 1 kg", 28_000, "sembako", 20, false},
	{"minyak", "Minyak Goreng 2 L", 18_000, "sembako", 20, false},
	{"gula", "Gula 1 kg", 15_000, "sembako", 20, false},
	// tiket acara
	{"tiket_konser", "Tiket Konser Rakyat", 5_000, "tiket", 5, true},
	{"tiket_layar", "Tiket Layar Tancap", 3_000, "tiket", 5, true},
	// perabot (Merdu Mall)
	{"tanaman", "Tanaman Hias", 75_000, "perabot", 4, false},
	{"lampu_hias", "Lampu Hias", 120_000, "perabot", 4, false},
	{"karpet", "Karpet Motif", 200_000, "perabot", 2, false},
	{"lukisan", "Lukisan Pemandangan", 250_000, "perabot", 4, false},
	{"rak_buku", "Rak Buku", 350_000, "perabot", 2, false},
	{"meja_makan", "Meja Makan", 500_000, "perabot", 1, false},
	{"sofa", "Sofa Empuk", 900_000, "perabot", 2, false},
	{"tv", "TV Layar Lebar", 1_500_000, "perabot", 1, false},
	// kendaraan pribadi (dealer di Merdu Mall)
	{"sepeda", "Sepeda Onthel", 300_000, "kendaraan", 1, false},
	{"motor", "Motor Bebek", 2_000_000, "kendaraan", 1, false},
	{"mobil", "Mobil Keluarga", 6_000_000, "kendaraan", 1, false},
}

func cariBarang(id string) (Barang, bool) {
	for _, b := range Katalog {
		if b.ID == id {
			return b, true
		}
	}
	return Barang{}, false
}

// BarangTas: isi tas warga.
type BarangTas struct {
	Barang string `json:"barang"`
	Jumlah int    `json:"jumlah"`
}

func isiTas(ctx context.Context, q db.Querier, wid int64) ([]BarangTas, error) {
	rows, err := q.Query(ctx, `SELECT barang, jumlah FROM tas_warga WHERE warga_id=$1 AND jumlah > 0 ORDER BY barang`, wid)
	if err != nil {
		return nil, err
	}
	defer rows.Close()
	hasil := []BarangTas{}
	for rows.Next() {
		var b BarangTas
		if err := rows.Scan(&b.Barang, &b.Jumlah); err != nil {
			return nil, err
		}
		hasil = append(hasil, b)
	}
	return hasil, rows.Err()
}

func (h *Handler) beli(w http.ResponseWriter, r *http.Request, wid int64, id string, balas func(int64, map[string]any)) {
	ctx := r.Context()
	b, ok := cariBarang(id)
	if !ok {
		galat(w, 400, "Barang tidak dikenal")
		return
	}
	tx, err := h.DB.Pool.Begin(ctx)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer func() { _ = tx.Rollback(ctx) }()
	var punya int
	err = tx.QueryRow(ctx, `SELECT jumlah FROM tas_warga WHERE warga_id=$1 AND barang=$2 FOR UPDATE`, wid, id).Scan(&punya)
	if err != nil && !errors.Is(err, pgx.ErrNoRows) {
		galat(w, 500, "Kesalahan server")
		return
	}
	if punya >= b.Maks {
		if b.Maks == 1 {
			galat(w, 409, "Kamu sudah punya "+b.Nama)
		} else {
			galat(w, 409, "Tas penuh untuk "+b.Nama)
		}
		return
	}
	saldo, err := ubah(ctx, tx, wid, -b.Harga, "Beli "+b.Nama, "beli")
	if errors.Is(err, errSaldoKurang) {
		galat(w, 402, "Saldo Kartu Merdu kurang untuk membeli "+b.Nama)
		return
	} else if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if err := catatKas(ctx, tx, PPN(b.Harga), "ppn", "PPN · "+b.Nama, wid, ""); err != nil { // PPN 11% termasuk harga -> Kas Pajak Warga
		galat(w, 500, "Kesalahan server")
		return
	}
	if _, err := tx.Exec(ctx,
		`INSERT INTO tas_warga(warga_id, barang, jumlah) VALUES($1,$2,1)
		 ON CONFLICT (warga_id, barang) DO UPDATE SET jumlah = tas_warga.jumlah + 1`, wid, id); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if err := tx.Commit(ctx); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tas, _ := isiTas(ctx, h.DB.Pool, wid)
	balas(saldo, map[string]any{"barang": b, "tas": tas})
}

func (h *Handler) pakai(w http.ResponseWriter, r *http.Request, wid int64, id string, balas func(int64, map[string]any)) {
	ctx := r.Context()
	b, ok := cariBarang(id)
	if !ok || !b.Habis {
		galat(w, 400, "Barang ini tidak habis dipakai")
		return
	}
	tag, err := h.DB.Pool.Exec(ctx,
		`UPDATE tas_warga SET jumlah = jumlah - 1 WHERE warga_id=$1 AND barang=$2 AND jumlah > 0`, wid, id)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if tag.RowsAffected() == 0 {
		galat(w, 409, "Tidak ada "+b.Nama+" di tas")
		return
	}
	var saldo int64
	_ = h.DB.Pool.QueryRow(ctx, `SELECT saldo FROM dompet WHERE warga_id=$1`, wid).Scan(&saldo)
	tas, _ := isiTas(ctx, h.DB.Pool, wid)
	balas(saldo, map[string]any{"barang": b, "tas": tas})
}

// KatalogHandler menangani GET /api/katalog (publik).
func KatalogHandler(w http.ResponseWriter, r *http.Request) {
	tulisJSON(w, 200, map[string]any{"barang": Katalog})
}

// Punya: apakah warga memiliki barang (dipakai paket lain, mis. perabot & kendaraan).
func Punya(ctx context.Context, q db.Querier, wid int64, id string) (int, error) {
	var n int
	err := q.QueryRow(ctx, `SELECT jumlah FROM tas_warga WHERE warga_id=$1 AND barang=$2`, wid, id).Scan(&n)
	if errors.Is(err, pgx.ErrNoRows) {
		return 0, nil
	}
	return n, err
}
