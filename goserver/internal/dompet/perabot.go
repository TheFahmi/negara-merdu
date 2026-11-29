package dompet

import (
	"net/http"
	"strings"

	"pinarak/internal/db"
	"pinarak/internal/warga"
)

// PERABOT RUMAH (29 Nov 2026): perabot yang dibeli di Merdu Mall ditata di
// salah satu titik kosong interior rumah (SlotPerabot titik; lihat
// web/game/perabot.js). Tamu yang berkunjung melihat tataan yang sama.

const SlotPerabot = 6

// PerabotRumah menangani GET /api/perabot?u=username (publik): {slot: barang}.
func (h *Handler) PerabotRumah(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()
	u := strings.TrimPrefix(strings.TrimSpace(r.URL.Query().Get("u")), "@")
	row, err := db.WargaByUsername(ctx, h.DB.Pool, u)
	if err != nil || row == nil {
		tulisJSON(w, 200, map[string]any{"slot": map[string]string{}})
		return
	}
	rows, err := h.DB.Pool.Query(ctx, `SELECT slot, barang FROM perabot_rumah WHERE warga_id=$1`, row.ID)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	defer rows.Close()
	slot := map[string]string{}
	for rows.Next() {
		var s int
		var b string
		if err := rows.Scan(&s, &b); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		slot[itoa(int64(s))] = b
	}
	if err := rows.Err(); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"slot": slot})
}

// TataPerabot menangani POST /api/rumah-saya/perabot (butuh sesi):
// {slot: 0..5, barang: id perabot | ""}. Jumlah perabot sejenis yang
// ditata tidak boleh melebihi yang dimiliki di tas.
func (h *Handler) TataPerabot(w http.ResponseWriter, r *http.Request) {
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
	slot := int(angka(data, "slot"))
	if slot < 0 || slot >= SlotPerabot {
		galat(w, 400, "Titik perabot tidak sah")
		return
	}
	id := strAmbil(data, "barang")
	if id == "" {
		if _, err := h.DB.Pool.Exec(ctx, `DELETE FROM perabot_rumah WHERE warga_id=$1 AND slot=$2`, row.ID, slot); err != nil {
			galat(w, 500, "Kesalahan server")
			return
		}
		tulisJSON(w, 200, map[string]any{"ok": true, "slot": slot, "barang": ""})
		return
	}
	b, ok := cariBarang(id)
	if !ok || b.Kategori != "perabot" {
		galat(w, 400, "Itu bukan perabot")
		return
	}
	punya, err := Punya(ctx, h.DB.Pool, row.ID, id)
	if err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	var dipakai int
	if err := h.DB.Pool.QueryRow(ctx,
		`SELECT COUNT(*) FROM perabot_rumah WHERE warga_id=$1 AND barang=$2 AND slot <> $3`, row.ID, id, slot).Scan(&dipakai); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	if dipakai >= punya {
		galat(w, 409, "Beli "+b.Nama+" dulu di Merdu Mall (semua sudah ditata)")
		return
	}
	if _, err := h.DB.Pool.Exec(ctx,
		`INSERT INTO perabot_rumah(warga_id, slot, barang) VALUES($1,$2,$3)
		 ON CONFLICT (warga_id, slot) DO UPDATE SET barang = EXCLUDED.barang`, row.ID, slot, id); err != nil {
		galat(w, 500, "Kesalahan server")
		return
	}
	tulisJSON(w, 200, map[string]any{"ok": true, "slot": slot, "barang": id})
}
