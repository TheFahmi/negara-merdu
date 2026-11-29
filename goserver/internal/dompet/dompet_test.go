package dompet

import (
	"reflect"
	"testing"
	"time"
)

// Vektor dari misiHari() di web/game/misi.js (node) — pemilihan misi harian
// di server WAJIB identik dengan klien.
func TestMisiHariSamaDenganKlien(t *testing.T) {
	ingin := map[string][]string{
		"2026-11-29": {"jauh", "krl1", "tamu"},
		"2026-11-30": {"utara", "kerja", "mall"},
		"2026-12-01": {"pasar", "jalan3", "hub"},
		"2026-12-25": {"utara", "jauh", "jalan1"},
		"2027-08-17": {"pasar", "kerja", "bus2"},
	}
	for tgl, v := range ingin {
		if got := MisiHari(tgl); !reflect.DeepEqual(got, v) {
			t.Errorf("%s: dapat %v, ingin %v", tgl, got, v)
		}
	}
}

func TestKatalogUnik(t *testing.T) {
	lihat := map[string]bool{}
	for _, b := range Katalog {
		if lihat[b.ID] {
			t.Errorf("id ganda %s", b.ID)
		}
		lihat[b.ID] = true
		if b.Harga <= 0 || b.Maks <= 0 {
			t.Errorf("%s: harga/maks tidak sah", b.ID)
		}
	}
}

func TestPPNTermasukHarga(t *testing.T) {
	for harga, ingin := range map[int64]int64{3_000: 297, 12_000: 1_189, 300_000: 29_730, 6_000_000: 594_595} {
		if got := PPN(harga); got != ingin {
			t.Errorf("PPN(%d) = %d, ingin %d", harga, got, ingin)
		}
	}
}

func TestAwalMingguSenin(t *testing.T) {
	cases := map[string]string{
		"2026-11-29T10:00:00+07:00": "2026-11-23", // Minggu -> Senin sebelumnya
		"2026-11-30T00:30:00+07:00": "2026-11-30", // Senin dini hari WIB
		"2026-11-29T17:30:00Z":      "2026-11-30", // Minggu 17:30 UTC = Senin 00:30 WIB
		"2026-12-02T12:00:00+07:00": "2026-11-30",
	}
	for s, ingin := range cases {
		tm, _ := time.Parse(time.RFC3339, s)
		if got := AwalMinggu(tm); got != ingin {
			t.Errorf("%s: %s, ingin %s", s, got, ingin)
		}
	}
}
