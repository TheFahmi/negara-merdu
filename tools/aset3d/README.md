# Perbaikan model GLB (aset3d)

`perbaikiModel.js` memperbaiki file `.glb` di `web/public/aset3d` **langsung di filenya**
(bukan tambalan saat game dimuat):

- kaca dibuat persis menutup bukaannya (tepi kaca memanjang sampai menyentuh kusen/tiang/rel
  tetangga; dua kaca bertetangga bertemu di tengah celah),
- `bus.glb`: dinding dalam di balik kaca depan & belakang dibuang,
- `krl.glb`: pintu ujung gerbong dibuang, gangway pejal diganti lorong berongga yang rapat,
  lengan pantograf gunting dibuang (game memasang pantograf lengan tunggal prosedural),
  tiang pegangan dipindah dari atas kursi ke area pintu.

```
npm i @gltf-transform/core@3
node tools/aset3d/perbaikiModel.js web/public/aset3d
```

Skrip menulis ulang SEMUA `.glb` di folder; kembalikan file yang tidak berubah dengan
`git checkout` bila perlu. Atribut ditulis terpisah (bukan interleaved) karena kode game
(`toNonIndexed` / `mergeBufferGeometries` three r128) tidak mendukung atribut interleaved.
Jalankan sekali saja pada file asli (skrip tidak idempoten untuk pembuangan/penggantian).
