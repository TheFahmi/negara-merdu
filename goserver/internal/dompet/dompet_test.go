package dompet

import (
	"reflect"
	"testing"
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
