package pembangunan

import "testing"

func TestDaftarFasilitasPersis(t *testing.T) {
	if len(Fasilitas) != 12 {
		t.Fatalf("jumlah fasilitas = %d, mau 12", len(Fasilitas))
	}
	mau := map[string][2]int{
		"taman": {1879, 5_000_000}, "lapangan": {2901, 8_000_000},
		"perpustakaan": {973, 12_000_000}, "balai_warga": {1029, 15_000_000},
		"sekolah": {1653, 20_000_000}, "puskesmas": {2941, 25_000_000},
		"pasar": {2269, 30_000_000}, "masjid": {2285, 40_000_000},
		"apartemen": {2120, 50_000_000}, "dapur_mbg": {1005, 35_000_000},
		"mall": {2917, 100_000_000}, "koperasi": {997, 32_000_000},
	}
	for _, f := range Fasilitas {
		m, ok := mau[f.Kunci]
		if !ok {
			t.Errorf("kunci tak dikenal: %s", f.Kunci)
			continue
		}
		blok := f.Bar*80 + f.Kol + 1
		if blok != m[0] || f.Biaya != m[1] {
			t.Errorf("%s: blok %d biaya %d, mau %d/%d", f.Kunci, blok, f.Biaya, m[0], m[1])
		}
		if _, ada := perKunci[f.Kunci]; !ada {
			t.Errorf("perKunci[%s] hilang", f.Kunci)
		}
	}
	if _, ada := perKunci["ngawur"]; ada {
		t.Error("perKunci kunci salah harus tidak ada")
	}
}

func TestFasilitasVotingTokoPancing(t *testing.T) {
	if len(FasilitasVoting) != 3 {
		t.Fatalf("jumlah fasilitas voting = %d, mau 3", len(FasilitasVoting))
	}
	f := FasilitasVoting[0]
	if f.Kunci != "toko_pancing" || f.Nama != "Toko Pancing" {
		t.Fatalf("fasilitas voting = %s/%s, mau toko_pancing/Toko Pancing", f.Kunci, f.Nama)
	}
	if blok := f.Bar*80 + f.Kol + 1; blok != 1882 {
		t.Errorf("blok toko_pancing = %d, mau 1882", blok)
	}
	if f.Kol != 41 || f.Bar != 23 {
		t.Errorf("kol/bar toko_pancing = %d/%d, mau 41/23", f.Kol, f.Bar)
	}
	if !f.Voting || f.Owner != "@drennvanzz_" {
		t.Errorf("voting/owner = %v/%q, mau true/@drennvanzz_", f.Voting, f.Owner)
	}
	if f.Biaya != 0 {
		t.Errorf("biaya toko_pancing = %d, mau 0 (kas tidak dipotong)", f.Biaya)
	}
	// Tidak menimpa / tidak menggeser 12 fasilitas baku.
	if len(Fasilitas) != 12 {
		t.Errorf("fasilitas baku berubah: %d", len(Fasilitas))
	}
	semua := SemuaFasilitas()
	if len(semua) != 15 || semua[12].Kunci != "toko_pancing" {
		t.Errorf("SemuaFasilitas = %d item, item ke-13 = %v", len(semua), semua[12].Kunci)
	}
	// Bloknya tidak bertabrakan dengan blok 12 fasilitas baku.
	for _, b := range Fasilitas {
		if b.Kol == f.Kol && b.Bar == f.Bar {
			t.Errorf("blok toko_pancing menimpa fasilitas baku %s", b.Kunci)
		}
	}
	if _, ada := perKunci["toko_pancing"]; !ada {
		t.Error("perKunci[toko_pancing] hilang")
	}
}

func TestFasilitasVotingWarteg(t *testing.T) {
	f := FasilitasVoting[1]
	if f.Kunci != "warteg" || f.Nama != "Warteg Bahari" {
		t.Fatalf("fasilitas voting ke-2 = %s/%s, mau warteg/Warteg Bahari", f.Kunci, f.Nama)
	}
	if blok := f.Bar*80 + f.Kol + 1; blok != 1883 {
		t.Errorf("blok warteg = %d, mau 1883", blok)
	}
	if f.Kol != 42 || f.Bar != 23 {
		t.Errorf("kol/bar warteg = %d/%d, mau 42/23", f.Kol, f.Bar)
	}
	if !f.Voting || f.Owner != "usulan warga" {
		t.Errorf("voting/owner = %v/%q, mau true/\"usulan warga\" (username pengusul tidak terbaca — jangan dikarang)", f.Voting, f.Owner)
	}
	if f.Biaya != 0 {
		t.Errorf("biaya warteg = %d, mau 0 (kas tidak dipotong)", f.Biaya)
	}
	semua := SemuaFasilitas()
	if len(semua) != 15 || semua[13].Kunci != "warteg" {
		t.Errorf("SemuaFasilitas = %d item, item ke-14 = %v", len(semua), semua[13].Kunci)
	}
	// Bloknya tidak bertabrakan dengan fasilitas baku maupun toko_pancing.
	// warung_madura DIKECUALIKAN: berbagi Blok 1883 dengan warteg memang
	// disengaja (perintah Fahmi "Madura dan warteg 1 blok", 2026-12-01).
	for _, b := range SemuaFasilitas() {
		if b.Kunci != "warteg" && b.Kunci != "warung_madura" && b.Kol == f.Kol && b.Bar == f.Bar {
			t.Errorf("blok warteg menimpa fasilitas %s", b.Kunci)
		}
	}
	if _, ada := perKunci["warteg"]; !ada {
		t.Error("perKunci[warteg] hilang")
	}
}

func TestFasilitasVotingWarungMadura(t *testing.T) {
	f := FasilitasVoting[2]
	if f.Kunci != "warung_madura" || f.Nama != "Warung Madura" {
		t.Fatalf("fasilitas voting ke-3 = %s/%s, mau warung_madura/Warung Madura", f.Kunci, f.Nama)
	}
	if blok := f.Bar*80 + f.Kol + 1; blok != 1883 {
		t.Errorf("blok warung_madura = %d, mau 1883", blok)
	}
	if f.Kol != 42 || f.Bar != 23 {
		t.Errorf("kol/bar warung_madura = %d/%d, mau 42/23", f.Kol, f.Bar)
	}
	if !f.Voting || f.Owner != "Agam Rizky" {
		t.Errorf("voting/owner = %v/%q, mau true/\"Agam Rizky\" (nama pengusul; username IG tidak terbaca — jangan dikarang)", f.Voting, f.Owner)
	}
	if f.Biaya != 0 {
		t.Errorf("biaya warung_madura = %d, mau 0 (kas tidak dipotong)", f.Biaya)
	}
	semua := SemuaFasilitas()
	if len(semua) != 15 || semua[14].Kunci != "warung_madura" {
		t.Errorf("SemuaFasilitas = %d item, item ke-15 = %v", len(semua), semua[14].Kunci)
	}
	// Berbagi blok HANYA dengan warteg (pasangan 1 bloknya); tidak
	// menimpa fasilitas baku maupun toko_pancing.
	for _, b := range SemuaFasilitas() {
		if b.Kunci != "warung_madura" && b.Kunci != "warteg" && b.Kol == f.Kol && b.Bar == f.Bar {
			t.Errorf("blok warung_madura menimpa fasilitas %s", b.Kunci)
		}
	}
	w := FasilitasVoting[1]
	if w.Kol != f.Kol || w.Bar != f.Bar {
		t.Errorf("warung_madura harus satu blok dengan warteg (%d,%d), dapat (%d,%d)", w.Kol, w.Bar, f.Kol, f.Bar)
	}
	if _, ada := perKunci["warung_madura"]; !ada {
		t.Error("perKunci[warung_madura] hilang")
	}
}
