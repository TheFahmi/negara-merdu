/* Perbaiki model GLB Negara Merdu langsung di file (bukan tambalan runtime):
   1. Kaca dibuat persis menutup bukaannya: tiap tepi kaca diperpanjang sampai
      menyentuh tetangga opak terdekat di bidang dinding yang sama (kusen,
      tiang, rel, pintu); bila tetangganya kaca lain, keduanya bertemu di
      tengah celah. Celah > 0,15 satuan file dianggap bukaan sungguhan
      (dibiarkan).
   2. bus.glb: dinding dalam tepat di balik kaca depan & belakang dibuang.
   3. krl.glb: pintu ujung gerbong (GangDoor/IntDoor) dibuang; gangway pejal
      diganti lorong berongga yang rapat ke kedua gerbong; lengan pantograf
      gunting (kepala melayang) dibuang (diganti pantograf prosedural di game).
   4. bus.glb: kaca depan dinaikkan sampai panel atas (dulu ada celah di
      kiri-kanan kotak trayek) dan pojok depan ditutup tiang-A (dulu celah
      tegak antara ujung dinding samping & kaca).
   Pakai: node perbaikiModel.js <folder-aset3d> */
const { NodeIO, VertexLayout } = require("@gltf-transform/core");
const path = require("path");
const fs = require("fs");

const dir = process.argv[2];
const io = new NodeIO().setVertexLayout(VertexLayout.SEPARATE); // atribut TERPISAH: kode game (toNonIndexed/merge) tidak mendukung interleaved

function mul(m, p) { // mat4 kolom-mayor * titik
  return [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];
}
function sejajar(m) { // tanpa rotasi (hanya translasi + skala per sumbu)
  return Math.abs(m[1]) + Math.abs(m[2]) + Math.abs(m[4]) + Math.abs(m[6]) + Math.abs(m[8]) + Math.abs(m[9]) < 1e-5;
}
function kotakDunia(node) {
  const mesh = node.getMesh(); if (!mesh) return null;
  const W = node.getWorldMatrix();
  const mn = [Infinity, Infinity, Infinity], mx = [-Infinity, -Infinity, -Infinity];
  for (const pr of mesh.listPrimitives()) {
    const a = pr.getAttribute("POSITION"); if (!a) continue;
    const lo = a.getMinNormalized ? a.getMin([]) : a.getMin([]), hi = a.getMax([]);
    for (const x of [lo[0], hi[0]]) for (const y of [lo[1], hi[1]]) for (const z of [lo[2], hi[2]]) {
      const p = mul(W, [x, y, z]);
      for (let k = 0; k < 3; k++) { mn[k] = Math.min(mn[k], p[k]); mx[k] = Math.max(mx[k], p[k]); }
    }
  }
  return { mn, mx };
}
const namaMat = (node) => { const m = node.getMesh(); if (!m) return ""; const p = m.listPrimitives()[0]; return (p && p.getMaterial() && p.getMaterial().getName()) || ""; };

async function perbaiki(file) {
  const doc = await io.read(file);
  const root = doc.getRoot();
  const nama = path.basename(file);
  const log = [];
  const buangPola = [];
  if (nama === "bus.glb") buangPola.push(/^Cabin_Wall(Front|Front_R|Rear)$/);
  if (nama === "krl.glb") buangPola.push(/_End[FR]_(GangDoor|IntDoor)$/, /_Panto_(Arm|Crossbars|Strip)/, /^Gangway_\d+_Rib_\d+$/);
  for (const n of root.listNodes()) if (buangPola.some((r) => r.test(n.getName()))) { log.push("buang " + n.getName()); n.dispose(); }

  // gangway pejal -> lorong berongga (geometri baru, material sama)
  if (nama === "krl.glb") {
    for (const n of root.listNodes()) {
      if (!/^Gangway_\d+$/.test(n.getName()) || !n.getMesh()) continue;
      const pr = n.getMesh().listPrimitives()[0], pos = pr.getAttribute("POSITION");
      const lo = pos.getMin([]), hi = pos.getMax([]);
      const W = hi[0] - lo[0], H = hi[1] - lo[1], D = (hi[2] - lo[2]) + 0.08, t = 0.1;
      const cx = (lo[0] + hi[0]) / 2, cy = (lo[1] + hi[1]) / 2, cz = (lo[2] + hi[2]) / 2;
      const kotak = [[t, H, D, cx - W / 2 + t / 2, cy, cz], [t, H, D, cx + W / 2 - t / 2, cy, cz], [W, t, D, cx, cy + H / 2 - t / 2, cz], [W - 2 * t, 0.02, D, cx, cy - H / 2 + 0.01, cz]];
      const P = [], N = [], I = [];
      for (const [w, h, d, x, y, z] of kotak) {
        const hx = w / 2, hy = h / 2, hz = d / 2;
        const sisi = [[[1, 0, 0], [[hx, -hy, -hz], [hx, hy, -hz], [hx, hy, hz], [hx, -hy, hz]]], [[-1, 0, 0], [[-hx, -hy, hz], [-hx, hy, hz], [-hx, hy, -hz], [-hx, -hy, -hz]]],
          [[0, 1, 0], [[-hx, hy, -hz], [-hx, hy, hz], [hx, hy, hz], [hx, hy, -hz]]], [[0, -1, 0], [[-hx, -hy, hz], [-hx, -hy, -hz], [hx, -hy, -hz], [hx, -hy, hz]]],
          [[0, 0, 1], [[-hx, -hy, hz], [hx, -hy, hz], [hx, hy, hz], [-hx, hy, hz]]], [[0, 0, -1], [[hx, -hy, -hz], [-hx, -hy, -hz], [-hx, hy, -hz], [hx, hy, -hz]]]];
        for (const [nrm, v4] of sisi) { const b = P.length / 3; for (const v of v4) { P.push(v[0] + x, v[1] + y, v[2] + z); N.push(...nrm); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
      }
      const buf = root.listBuffers()[0];
      const aP = doc.createAccessor().setType("VEC3").setArray(new Float32Array(P)).setBuffer(buf);
      const aN = doc.createAccessor().setType("VEC3").setArray(new Float32Array(N)).setBuffer(buf);
      const aI = doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(I)).setBuffer(buf);
      const prBaru = doc.createPrimitive().setAttribute("POSITION", aP).setAttribute("NORMAL", aN).setIndices(aI).setMaterial(pr.getMaterial());
      const meshBaru = doc.createMesh(n.getName()).addPrimitive(prBaru);
      n.setMesh(meshBaru);
      log.push("gangway berongga " + n.getName());
    }
  }

  // KRL: tiang pegangan GLB berdiri DI ATAS kursi (x ±0,39 di depan
  // bangku). Diganti tiang di area pintu (vestibula, tanpa bangku): 4 tiang
  // per pintu di tepi lorong, lantai sampai plafon.
  if (nama === "krl.glb") {
    for (const n of root.listNodes()) {
      const m = /^(Head|Mid|Tail)_GrabPoles$/.exec(n.getName()); if (!m || !n.getMesh()) continue;
      const pre = m[1], T = n.getWorldMatrix();
      const pintu = root.listNodes().filter((x) => new RegExp("^" + pre + "_DoorPanel_L\\d_Glass$").test(x.getName())).map((x) => { const k = kotakDunia(x); return (k.mn[2] + k.mx[2]) / 2 - T[14]; });
      const pr0 = n.getMesh().listPrimitives()[0], lo = pr0.getAttribute("POSITION").getMin([]), hi = pr0.getAttribute("POSITION").getMax([]);
      const y0 = lo[1], y1 = hi[1], r = 0.012, P = [], N = [], I = [];
      for (const zc of pintu) for (const x of [-0.33, 0.33]) for (const dz of [-0.3, 0.3]) {
        const b = P.length / 3, seg = 6;
        for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2, cx = Math.cos(a), cz = Math.sin(a); P.push(x + cx * r, y0, zc + dz + cz * r, x + cx * r, y1, zc + dz + cz * r); N.push(cx, 0, cz, cx, 0, cz); }
        for (let i = 0; i < seg; i++) { const a = b + i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      }
      const buf = root.listBuffers()[0];
      const prBaru = doc.createPrimitive()
        .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(new Float32Array(P)).setBuffer(buf))
        .setAttribute("NORMAL", doc.createAccessor().setType("VEC3").setArray(new Float32Array(N)).setBuffer(buf))
        .setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(I)).setBuffer(buf)).setMaterial(pr0.getMaterial());
      n.setMesh(doc.createMesh(n.getName()).addPrimitive(prBaru));
      log.push("tiang pegangan " + n.getName() + " -> " + pintu.length * 4 + " tiang di area pintu");
    }
  }

  // bus: kabin tanpa lampu -> tambah 2 lajur lampu plafon (material
  // IntLampShade, sama seperti KRL; game menyalakannya). Idempoten.
  if (nama === "bus.glb" && !root.listNodes().some((n) => n.getName() === "Int_LightStrip_L")) {
    const plafon = root.listNodes().find((n) => n.getName() === "Cabin_Ceiling");
    if (plafon) {
      const k = kotakDunia(plafon), buf = root.listBuffers()[0];
      const mat = root.listMaterials().find((m) => m.getName() === "IntLampShade") || doc.createMaterial("IntLampShade").setBaseColorFactor([1, 0.97, 0.88, 1]).setEmissiveFactor([1, 0.94, 0.8]).setRoughnessFactor(0.4).setMetallicFactor(0);
      const scene = root.listScenes()[0];
      for (const [nm, x] of [["Int_LightStrip_L", -0.24], ["Int_LightStrip_R", 0.24]]) {
        const w = 0.07, h = 0.012, d = (k.mx[2] - k.mn[2]) - 0.3, y = k.mn[1] - h / 2, z = (k.mn[2] + k.mx[2]) / 2;
        const hx = w / 2, hy = h / 2, hz = d / 2;
        const v = [[-hx, -hy, -hz], [hx, -hy, -hz], [hx, -hy, hz], [-hx, -hy, hz], [-hx, hy, -hz], [hx, hy, -hz], [hx, hy, hz], [-hx, hy, hz]];
        const P = [], N = [], I = [];
        const muka = [[[0, -1, 0], [0, 1, 2, 3]], [[0, 1, 0], [4, 7, 6, 5]], [[1, 0, 0], [1, 5, 6, 2]], [[-1, 0, 0], [0, 3, 7, 4]], [[0, 0, 1], [3, 2, 6, 7]], [[0, 0, -1], [0, 4, 5, 1]]];
        for (const [nrm, q] of muka) { const b = P.length / 3; for (const i of q) { P.push(v[i][0] + x, v[i][1] + y, v[i][2] + z); N.push(...nrm); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
        const pr = doc.createPrimitive().setMaterial(mat)
          .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(new Float32Array(P)).setBuffer(buf))
          .setAttribute("NORMAL", doc.createAccessor().setType("VEC3").setArray(new Float32Array(N)).setBuffer(buf))
          .setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(I)).setBuffer(buf));
        scene.addChild(doc.createNode(nm).setMesh(doc.createMesh(nm).addPrimitive(pr)));
      }
      log.push("lampu plafon bus ditambah");
    }
  }

  // bus: kaca depan rapat ke panel atas + tiang-A di kedua pojok depan. Idempoten.
  if (nama === "bus.glb" && !root.listNodes().some((n) => n.getName() === "A_Pillar_L")) {
    const atas = root.listNodes().find((n) => n.getName() === "Front_Top");
    const yAtas = atas ? kotakDunia(atas).mn[1] : null;
    for (const n of root.listNodes()) {
      if (!/^Windshield_[LR]$/.test(n.getName()) || !yAtas) continue;
      const pos = n.getMesh().listPrimitives()[0].getAttribute("POSITION"), hi = pos.getMax([]), v = [];
      for (let i = 0; i < pos.getCount(); i++) { pos.getElement(i, v); if (Math.abs(v[1] - hi[1]) < 1e-4) { v[1] = yAtas; pos.setElement(i, v); } }
      log.push("kaca depan " + n.getName() + " dinaikkan ke " + yAtas.toFixed(3));
    }
    const sampingL = root.listNodes().find((n) => n.getName() === "SideL_RailTop"), kaca = root.listNodes().find((n) => n.getName() === "Windshield_L");
    if (sampingL && kaca && yAtas) {
      const kS = kotakDunia(sampingL), kK = kotakDunia(kaca), buf = root.listBuffers()[0];
      const mat = root.listMaterials().find((m) => m.getName() === "FlatCharcoal");
      const x0 = kS.mn[0], x1 = kS.mx[0], z0 = kS.mx[2], z1 = kK.mx[2], y0 = kK.mn[1], y1 = yAtas + 0.005;
      for (const [nm, sx] of [["A_Pillar_L", 1], ["A_Pillar_R", -1]]) {
        const xa = sx > 0 ? x0 : -x1, xb = sx > 0 ? x1 : -x0;
        const v = [[xa, y0, z0], [xb, y0, z0], [xb, y0, z1], [xa, y0, z1], [xa, y1, z0], [xb, y1, z0], [xb, y1, z1], [xa, y1, z1]];
        const P = [], N = [], I = [];
        const muka = [[[0, -1, 0], [0, 1, 2, 3]], [[0, 1, 0], [4, 7, 6, 5]], [[1, 0, 0], [1, 5, 6, 2]], [[-1, 0, 0], [0, 3, 7, 4]], [[0, 0, 1], [3, 2, 6, 7]], [[0, 0, -1], [0, 4, 5, 1]]];
        for (const [nrm, q] of muka) { const b = P.length / 3; for (const i of q) { P.push(...v[i]); N.push(...nrm); } I.push(b, b + 1, b + 2, b, b + 2, b + 3); }
        const pr = doc.createPrimitive().setMaterial(mat)
          .setAttribute("POSITION", doc.createAccessor().setType("VEC3").setArray(new Float32Array(P)).setBuffer(buf))
          .setAttribute("NORMAL", doc.createAccessor().setType("VEC3").setArray(new Float32Array(N)).setBuffer(buf))
          .setIndices(doc.createAccessor().setType("SCALAR").setArray(new Uint16Array(I)).setBuffer(buf));
        root.listScenes()[0].addChild(doc.createNode(nm).setMesh(doc.createMesh(nm).addPrimitive(pr)));
      }
      log.push("tiang-A pojok depan bus ditambah");
    }
  }

  // rapatkan kaca
  const semua = root.listNodes().filter((n) => n.getMesh()).map((n) => ({ n, k: kotakDunia(n), kaca: namaMat(n) === "FlatGlass", W: n.getWorldMatrix() }));
  const rencana = [];
  for (const g of semua) {
    if (!g.kaca || !g.k || !sejajar(g.W)) continue;
    const s = [0, 1, 2].map((a) => g.k.mx[a] - g.k.mn[a]);
    const tipis = s.indexOf(Math.min(...s));
    const bidang = [0, 1, 2].filter((a) => a !== tipis);
    const baru = { mn: g.k.mn.slice(), mx: g.k.mx.slice() };
    for (const a of bidang) {
      const b = bidang.find((x) => x !== a);
      for (const arah of [1, -1]) {
        const tepi = arah > 0 ? g.k.mx[a] : g.k.mn[a];
        let terbaik = null;
        for (const o of semua) {
          if (o === g || !o.k) continue;
          if (o.k.mx[tipis] < g.k.mn[tipis] - 0.02 || o.k.mn[tipis] > g.k.mx[tipis] + 0.02) continue; // bidang dinding sama
          if (o.k.mx[b] < g.k.mn[b] + 0.01 || o.k.mn[b] > g.k.mx[b] - 0.01) continue;           // sejajar di sumbu lain
          const dekat = arah > 0 ? o.k.mn[a] : o.k.mx[a];
          const celah = (dekat - tepi) * arah;
          if (celah < -0.001) { // tetangga menumpuk tepi ini
            // tetangga sudah menumpuk/menyentuh tepi ini -> tidak ada celah di sisi ini
            const menutup = (arah > 0 ? (o.k.mn[a] <= tepi + 0.001 && o.k.mx[a] >= tepi) : (o.k.mx[a] >= tepi - 0.001 && o.k.mn[a] <= tepi))
              && o.k.mn[b] <= g.k.mn[b] + 0.01 && o.k.mx[b] >= g.k.mx[b] - 0.01; // menutup SELURUH panjang tepi
            if (menutup && !o.kaca) { terbaik = { celah: 0 }; break; }
            continue;
          }
          if (celah > 0.15) continue;
          if (!terbaik || celah < terbaik.celah) terbaik = { celah, kaca: o.kaca };
        }
        if (!terbaik || terbaik.celah <= 0.0005) continue;
        const tambah = terbaik.kaca ? terbaik.celah / 2 : terbaik.celah + 0.001;
        if (arah > 0) baru.mx[a] += tambah; else baru.mn[a] -= tambah;
      }
    }
    if (bidang.some((a) => Math.abs(baru.mn[a] - g.k.mn[a]) > 1e-4 || Math.abs(baru.mx[a] - g.k.mx[a]) > 1e-4)) rencana.push({ g, baru });
  }
  for (const { g, baru } of rencana) {
    const m = g.W; // sejajar: dunia = lokal * skala + translasi
    const sk = [m[0], m[5], m[10]], tr = [m[12], m[13], m[14]];
    const loMn = [0, 1, 2].map((a) => (baru.mn[a] - tr[a]) / sk[a]), loMx = [0, 1, 2].map((a) => (baru.mx[a] - tr[a]) / sk[a]);
    for (const pr of g.n.getMesh().listPrimitives()) {
      let pos = pr.getAttribute("POSITION");
      if (pos.listParents().filter((p) => p.propertyType === "Primitive").length > 1) { pos = pos.clone(); pr.setAttribute("POSITION", pos); }
      const lo = pos.getMin([]), hi = pos.getMax([]), arr = pos.getArray().slice();
      const fMn = [0, 1, 2].map((a) => Math.min(loMn[a], loMx[a])), fMx = [0, 1, 2].map((a) => Math.max(loMn[a], loMx[a]));
      for (let i = 0; i < arr.length; i += 3) for (let a = 0; a < 3; a++) {
        const span = hi[a] - lo[a]; if (span < 1e-6) continue;
        arr[i + a] = fMn[a] + (arr[i + a] - lo[a]) / span * (fMx[a] - fMn[a]);
      }
      pos.setArray(arr);
    }
    const d = [0, 1, 2].map((a) => ((baru.mx[a] - baru.mn[a]) - (g.k.mx[a] - g.k.mn[a])).toFixed(3));
    log.push("kaca " + g.n.getName() + " +[" + d.join(",") + "]");
  }
  await io.write(file, doc);
  return log;
}

(async () => {
  for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".glb"))) {
    const log = await perbaiki(path.join(dir, f));
    console.log("== " + f + " (" + log.length + " perubahan)");
    for (const l of log) console.log("  " + l);
  }
})();
