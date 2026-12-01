#!/usr/bin/env python3
"""Capture video PAMER KENDARAAN GLB Negara Merdu di ALIENWARE — resep Ep5v3/Ep6/KT/DM
+ registry kendaraan GLB (next35/next37):
- Bus & KRL GLB: userData.pintu / userData.gerbong (sama seperti prosedural).
- Polisi patroli: grup userData.merah/biru (keamanan.js).
- Kendaraan statis GLB (sedan pajangan, jip, ambulans, truk boks/bak/terpal,
  motor, becak): dikenali dari nama node khas GLB, akar klon dicari dengan
  memanjat ancestor selama bbox masih ukuran kendaraan.
- Chrome headless GPU (profil ep10cap-profile, port 9333), kota UTUH,
  bayangan aktif, kualitas 'tinggi'. Animator rAF (legs) / kamera ikut objek.
- TANPA minterpolate / setpts di rakit — resample nearest-timestamp saja.
PK_MODE=recon|probe|full ; PK_SHOTS=d1,bl,bd,kl,kb,kd,pol,sed,jip,amb,boks,bak,terpal,mot,bec,p7
Jalan di Alienware: python.exe pk_capture_aw.py
"""
import base64, json, math, os, sys, threading, time, urllib.request
import websocket

CDP = "http://127.0.0.1:9333"
BASE = r"C:\Users\alienware\ep10cap"
OUTDIR = os.path.join(BASE, "frames")
os.makedirs(OUTDIR, exist_ok=True)
LOG = open(os.path.join(BASE, "capture.log"), "a", buffering=1)
MODE = os.environ.get("PK_MODE", "full").strip()
SHOTS = [s.strip() for s in os.environ.get(
    "PK_SHOTS", "d1,bl,bd,kl,kb,kd,pol,sed,jip,amb,boks,bak,terpal,mot,bec,p7").split(",") if s.strip()]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=LOG, flush=True)
    print(time.strftime("%H:%M:%S"), *a, flush=True)


SISIPAN = (
    "\n;(function(){try{"
    "try{localStorage.setItem('pinarak_kualitas','tinggi');}catch(e){}"
    "window.__renderers=[];window.__fc=0;window.__errs=[];"
    "window.__anim={legs:[],t0:0,aktif:false};"
    "window.__ikut=null;"
    "window.__setLegs=function(legs){window.__anim.legs=legs||[];};"
    "window.__startAnim=function(){window.__anim.t0=performance.now();window.__anim.aktif=true;};"
    "window.__stopAnim=function(){window.__anim.aktif=false;};"
    "window.__setIkut=function(obj,off,look,lerp){window.__ikut={obj:obj,off:off,look:look,lerp:(lerp==null?1:lerp),snap:true};};"
    "window.__lepasIkut=function(){window.__ikut=null;};"
    "function posePada(t){var legs=window.__anim.legs;if(!legs.length)return null;"
    "  for(var i=0;i<legs.length;i++){var L=legs[i];"
    "    if(t<=L.t1||i===legs.length-1){var u=(t-L.t0)/Math.max(0.001,(L.t1-L.t0));"
    "      u=Math.max(0,Math.min(1,u));u=u*u*(3-2*u);"
    "      return {p:[L.p1[0]+(L.p2[0]-L.p1[0])*u,L.p1[1]+(L.p2[1]-L.p1[1])*u,L.p1[2]+(L.p2[2]-L.p1[2])*u],"
    "              l:[L.l1[0]+(L.l2[0]-L.l1[0])*u,L.l1[1]+(L.l2[1]-L.l1[1])*u,L.l1[2]+(L.l2[2]-L.l1[2])*u]};}}"
    "  return null;}"
    "var NS=window.THREE;"
    "if(NS&&NS.WebGLRenderer){"
    "  var A=NS.WebGLRenderer;"
    "  function B(){var r=Reflect.construct(A,arguments);"
    "    var idx=window.__renderers.length;window.__renderers.push(r);"
    "    if(idx===0){var ro=r.render.bind(r);"
    "      r.render=function(scene,camera){"
    "        try{"
    "          if(window.__ikut&&window.__ikut.obj&&camera){var ik=window.__ikut;"
    "            var tp=ik.obj.localToWorld(new NS.Vector3(ik.off[0],ik.off[1],ik.off[2]));"
    "            var tl=ik.obj.localToWorld(new NS.Vector3(ik.look[0],ik.look[1],ik.look[2]));"
    "            if(ik.snap||ik.lerp>=1){camera.position.copy(tp);}else{camera.position.lerp(tp,ik.lerp);}"
    "            ik.snap=false;camera.lookAt(tl);}"
    "          else if(window.__anim.aktif&&camera){var t=(performance.now()-window.__anim.t0)/1000;"
    "            var ps=posePada(t);if(ps){camera.position.set(ps.p[0],ps.p[1],ps.p[2]);camera.lookAt(ps.l[0],ps.l[1],ps.l[2]);}}"
    "        }catch(e){}"
    "        var out=ro(scene,camera);window.__fc++;return out;};}"
    "    return r;}"
    "  B.prototype=A.prototype;Object.setPrototypeOf(B,A);"
    "  NS.WebGLRenderer=B;window.__sisipanAktif=true;"
    "}"
    "}catch(e){(window.__errKumpul=window.__errKumpul||[]).push('sisipan: '+e.message);}})();\n"
)

CSS_HOOK = r"""
(() => {
  const css = '#hud,#gerbang,#muat,#kartu,[id$="-overlay"]{display:none!important}';
  const pasang = () => {
    if (document.getElementById('gaya-syuting')) return;
    const st = document.createElement('style'); st.id = 'gaya-syuting';
    st.textContent = css; (document.head || document.documentElement).appendChild(st);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', pasang); else pasang();
  return 'css-ok';
})()
"""

FUNGSI = r"""
(() => {
  window.__cariKend = function(){
    var km = window.__kotaMassal; var sc = km.grup; while (sc.parent) sc = sc.parent;
    var bus = [], krl = [];
    sc.traverse(function(o){
      if (o.userData && o.userData.gerbong) krl.push(o);
      else if (o.userData && Array.isArray(o.userData.pintu) && o.isGroup) {
        var p = o.parent;
        if (!(p && p.userData && p.userData.gerbong)) bus.push(o);
      }
    });
    window.__bus = bus; window.__krl = krl;
    return JSON.stringify({bus: bus.length, krl: krl.length,
      gerbong: krl.map(function(k){ return k.userData.gerbong.length; })});
  };
  function akarKlon(o){
    var root = o, cur = o;
    for (var i = 0; i < 6 && cur.parent; i++){
      var p = cur.parent, n = 0;
      p.traverse(function(){ n++; });
      if (n > 700) break;
      var bb = new THREE.Box3().setFromObject(p);
      var sz = bb.getSize(new THREE.Vector3());
      if (Math.max(sz.x, sz.z) > 11 || sz.y > 6.5) break;
      root = p; cur = p;
    }
    return root;
  }
  function infoObj(o){
    var v = new THREE.Vector3(); o.getWorldPosition(v);
    var q = new THREE.Quaternion(); o.getWorldQuaternion(q);
    var e = new THREE.Euler().setFromQuaternion(q, 'YXZ');
    return {x: +v.x.toFixed(1), y: +v.y.toFixed(1), z: +v.z.toFixed(1), yaw: +e.y.toFixed(2)};
  }
  window.__cariStatis = function(){
    var km = window.__kotaMassal; var sc = km.grup; while (sc.parent) sc = sc.parent;
    var MARK = {'CanvasRoof':'terpal','BoksWall_R':'boks','BakWall_R':'bak',
      'StretcherBase':'ambulans','BenchSeat':'becak','Cowl':'motor','TubSide_L':'jip'};
    var hasil = {}, seen = [];
    function catat(jenis, root){
      if (seen.indexOf(root) >= 0) return;
      seen.push(root);
      (hasil[jenis] = hasil[jenis] || []).push(root);
    }
    var polisi = [];
    sc.traverse(function(o){
      if (o.isGroup && o.userData && o.userData.merah && o.userData.biru) polisi.push(o);
    });
    polisi.forEach(function(r){ catat('polisi', r); });
    sc.traverse(function(o){
      var jenis = null;
      if (o.name && MARK[o.name]) jenis = MARK[o.name];
      if (!jenis && o.isMesh && o.material && o.material.name === 'FlatAmbulanceRed') jenis = 'ambulans';
      if (!jenis && o.name === 'SideSkin_L_07') jenis = 'sedan';
      if (!jenis) return;
      catat(jenis, akarKlon(o));
    });
    window.__statis = hasil;
    var ringkas = {};
    for (var j in hasil) ringkas[j] = hasil[j].map(infoObj);
    return JSON.stringify(ringkas);
  };
  window.__posSemua = function(){
    var out = [];
    (window.__bus || []).forEach(function(b, i){ out.push({j:'b', i:i, x:+b.position.x.toFixed(2), y:+b.position.y.toFixed(2), z:+b.position.z.toFixed(2)}); });
    (window.__krl || []).forEach(function(k, ti){ k.userData.gerbong.forEach(function(c, ci){ out.push({j:'k', i:ti*10+ci, x:+c.position.x.toFixed(2), y:+c.position.y.toFixed(2), z:+c.position.z.toFixed(2)}); }); });
    if (window.__statis) for (var j in window.__statis) {
      window.__statis[j].forEach(function(r, i){
        var v = new THREE.Vector3(); r.getWorldPosition(v);
        out.push({j:'s_' + j, i:i, x:+v.x.toFixed(2), y:+v.y.toFixed(2), z:+v.z.toFixed(2)});
      });
    }
    return JSON.stringify(out);
  };
  window.__ikutBus = function(i, off, look, lerp){ window.__setIkut(window.__bus[i], off, look, lerp); return 'ikut-bus-' + i; };
  window.__ikutKrl = function(ti, ci, off, look, lerp){ window.__setIkut(window.__krl[ti].userData.gerbong[ci], off, look, lerp); return 'ikut-krl-' + ti + '-' + ci; };
  window.__ikutStatis = function(jenis, i, off, look, lerp){ window.__setIkut(window.__statis[jenis][i], off, look, lerp); return 'ikut-' + jenis + '-' + i; };
  window.__infoStatis = function(jenis, i){ return JSON.stringify(infoObj(window.__statis[jenis][i])); };
  return 'fungsi-ok';
})()
"""

STASIUN_POS = [(385.0, 931.0), (7.0, -1757.0)]  # Merdu (selatan), Merdu Utara

# ---------- koneksi ----------
try:
    for t in json.load(urllib.request.urlopen(CDP + "/json/list", timeout=10)):
        if t.get("type") == "page" and ("merdu.id" in t.get("url", "") or "pinarak" in t.get("url", "")):
            urllib.request.urlopen(CDP + "/json/close/" + t["id"], timeout=10)
            log("tab lama ditutup:", t["id"][:8])
    time.sleep(1)
except Exception as e:
    log("tutup tab lama gagal:", str(e)[:100])

req = urllib.request.Request(CDP + "/json/new?about:blank", method="PUT")
tab = json.load(urllib.request.urlopen(req, timeout=15))
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
mid = 0
menunggu = {}
meta = []
seg_now = [None]
seg_t0 = [0.0]
seg_count = {}
events = {}

ws_lock = threading.Lock()
fetch_queue = []


def kirim(method, params):
    global mid
    with ws_lock:
        mid += 1
        ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        return mid


def _receiver():
    while True:
        try:
            m = json.loads(ws.recv())
        except Exception as e:
            if "closed" in str(e).lower():
                return
            continue
        meth = m.get("method")
        if meth == "Fetch.requestPaused":
            fetch_queue.append(m["params"])
        elif meth == "Page.screencastFrame":
            try:
                tangani_frame(m["params"])
            except Exception:
                pass
        elif "id" in m:
            menunggu[m["id"]] = m


def pompa(batas=0.2):
    t0 = time.time()
    while fetch_queue:
        tangani_fetch(fetch_queue.pop(0))
    sisa = batas - (time.time() - t0)
    if sisa > 0:
        time.sleep(sisa)


def tunggu(mid_target, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if mid_target in menunggu:
            return menunggu.pop(mid_target)
        pompa(0.05)
    raise TimeoutError("tunggu " + str(mid_target))


def tangani_fetch(p):
    rid = p["requestId"]
    url = p.get("request", {}).get("url", "")
    resp = tunggu(kirim("Fetch.getResponseBody", {"requestId": rid}))
    r = resp.get("result", {})
    body = r.get("body", "")
    if r.get("base64Encoded"):
        body = base64.b64decode(body).decode("utf-8", "replace")
    headers = [{"name": h["name"], "value": h["value"]} for h in p.get("responseHeaders", [])
               if h["name"].lower() not in ("content-length",)]
    if "three.min.js" in url:
        body = body + SISIPAN
        log("FETCH: three.min.js disisipi animator+ikut")
    tunggu(kirim("Fetch.fulfillRequest", {
        "requestId": rid,
        "responseCode": p.get("responseStatusCode", 200),
        "responseHeaders": headers,
        "body": base64.b64encode(body.encode()).decode(),
    }))


def tangani_frame(p):
    seg = seg_now[0]
    kirim("Page.screencastFrameAck", {"sessionId": p["sessionId"]})
    if seg is None:
        return
    idx = seg_count.get(seg, 0)
    seg_count[seg] = idx + 1
    data = base64.b64decode(p["data"])
    with open(os.path.join(OUTDIR, "%s_%04d.jpg" % (seg, idx)), "wb") as fh:
        fh.write(data)
    meta.append([seg, idx, round(time.time() - seg_t0[0], 3), p["metadata"]["timestamp"]])


def cmd(method, **params):
    return tunggu(kirim(method, params))


def ev(expr, await_promise=False):
    r = cmd("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=await_promise)
    res = r.get("result", {})
    if "exceptionDetails" in res:
        return "EXC: " + str(res["exceptionDetails"].get("exception", {}).get("description", res["exceptionDetails"].get("text")))[:250]
    return res.get("result", {}).get("value")


ws.settimeout(None)
threading.Thread(target=_receiver, daemon=True).start()
cmd("Runtime.enable")
cmd("Page.enable")
cmd("Fetch.enable", patterns=[{"urlPattern": "*three.min.js*", "requestStage": "Response"}])
cmd("Emulation.setDeviceMetricsOverride", width=720, height=1280, deviceScaleFactor=1, mobile=False)
try:
    cmd("Page.bringToFront")
    log("bringToFront ok")
except Exception as e:
    log("bringToFront gagal:", str(e)[:80])
log("navigasi...")
cmd("Page.navigate", url="https://merdu.id/")
try:
    cmd("Page.bringToFront")
except Exception:
    pass


def tunggu_kota(timeout=420):
    t0 = time.time()
    s = None
    while time.time() - t0 < timeout:
        time.sleep(2)
        s = ev("JSON.stringify({km: !!window.__kotaMassal, fc: window.__fc || 0, sisip: !!window.__sisipanAktif,"
               " muat: (function(){var e=document.getElementById('muat'); if(!e) return 'tidak-ada';"
               " var cs=getComputedStyle(e); return cs.display+'/'+cs.opacity;})()})")
        try:
            d = json.loads(s)
        except Exception:
            d = {}
        muat = str(d.get("muat", ""))
        muat_hilang = muat == "tidak-ada" or muat.startswith("none") or muat.endswith("/0")
        if d.get("km") and d.get("fc", 0) > 30 and muat_hilang:
            log("kota siap:", s)
            return True
        if int(time.time() - t0) % 30 < 3:
            log("  tunggu kota:", s)
    log("TIMEOUT tunggu kota:", s)
    return False


if not tunggu_kota():
    sys.exit(1)

gl = ev("(()=>{const c=document.createElement('canvas');const g=c.getContext('webgl2')||c.getContext('webgl');"
        "const e=g.getExtension('WEBGL_debug_renderer_info');"
        "return e?g.getParameter(e.UNMASKED_RENDERER_WEBGL):g.getParameter(g.RENDERER);})()")
log("WEBGL_RENDERER:", gl)
ev(CSS_HOOK)
log("fungsi:", ev(FUNGSI))
reg = ev("window.__cariKend()")
log("registrasi kendaraan:", reg)
try:
    REG = json.loads(reg)
except Exception:
    REG = {}
stat = ev("window.__cariStatis()")
log("statis:", (stat or "")[:600])
try:
    STAT = json.loads(stat)
except Exception:
    STAT = {}

cmd("Page.startScreencast", format="jpeg", quality=88, maxWidth=720, maxHeight=1280, everyNthFrame=1)
pompa(1.0)

# ---------- pantau posisi ----------
KEC = {}
POS = {}
DWELL = {}
DWELL_LOG = []


def poll(dt_tunggu=0.45):
    t_awal = time.time()
    s = ev("window.__posSemua()")
    t_ini = time.time()
    try:
        daftar = json.loads(s)
    except Exception:
        daftar = []
    kini = {}
    for d in daftar:
        k = "%s%d" % (d["j"], d["i"])
        kini[k] = (d["x"], d["z"])
        if k in POS:
            px, pz, pt = POS[k]
            v = ((d["x"] - px) ** 2 + (d["z"] - pz) ** 2) ** 0.5 / max(0.05, t_ini - pt)
            KEC[k] = 0.55 * KEC.get(k, v) + 0.45 * v
        POS[k] = (d["x"], d["z"], t_ini)
        v = KEC.get(k, 9)
        if v < 0.3:
            if k not in DWELL:
                DWELL[k] = {"mulai": t_ini, "x": d["x"], "z": d["z"]}
        else:
            if k in DWELL and t_ini - DWELL[k]["mulai"] >= 1.2:
                DWELL_LOG.append({"k": k, "t0": DWELL[k]["mulai"], "t1": t_ini,
                                   "x": DWELL[k]["x"], "z": DWELL[k]["z"]})
            DWELL.pop(k, None)
    sisa = dt_tunggu - (time.time() - t_awal)
    if sisa > 0:
        pompa(sisa)
    return kini


def tunggu_sampai(syarat, timeout, dt=0.45):
    t0 = time.time()
    while time.time() - t0 < timeout:
        kini = poll(dt)
        r = syarat(kini, time.time())
        if r:
            return r
    return None


def seg_mulai(nama):
    seg_t0[0] = time.time()
    seg_now[0] = nama


def seg_selesai(nama, info=None):
    seg_now[0] = None
    ev("window.__lepasIkut()")
    ev("window.__stopAnim()")
    pompa(0.3)
    m = [row for row in meta if row[0] == nama]
    json.dump(m, open(os.path.join(BASE, "meta_%s.json" % nama), "w"))
    events[nama] = {"frame": len(m), "info": info or {}}
    json.dump(events, open(os.path.join(BASE, "events.json"), "w"), indent=1)
    log("seg %s selesai: %d frame, info=%s" % (nama, len(m), json.dumps(info or {})[:220]))


def jalankan_legs(nama, dur, legs):
    ev("window.__setLegs(%s)" % json.dumps(
        [{"t0": f0 * dur, "t1": f1 * dur, "p1": p1, "l1": l1, "p2": p2, "l2": l2}
         for (p1, l1, p2, l2, f0, f1) in legs]))
    ev("window.__startAnim()")
    seg_mulai(nama)
    t0 = time.time()
    while time.time() - t0 < dur:
        poll(0.3)
    seg_selesai(nama, {"dur": dur})


def cluster_halte():
    titik = [(d["x"], d["z"]) for d in DWELL_LOG if d["k"].startswith("b") and 3.5 <= d["t1"] - d["t0"] <= 12.0]
    clusters = []
    for (x, z) in titik:
        for c in clusters:
            if ((x - c[0]) ** 2 + (z - c[1]) ** 2) ** 0.5 < 14:
                c[2] += 1
                c[0] = (c[0] * (c[2] - 1) + x) / c[2]
                c[1] = (c[1] * (c[2] - 1) + z) / c[2]
                break
        else:
            clusters.append([x, z, 1])
    return clusters


def dekat_halte(x, z, clusters, maks=13):
    return any(((x - c[0]) ** 2 + (z - c[1]) ** 2) ** 0.5 < maks for c in clusters)


def info_statis(jenis, i):
    s = ev("window.__infoStatis('%s', %d)" % (jenis, i))
    try:
        return json.loads(s)
    except Exception:
        return None


def shot_orbit(nama, jenis, idx, r=8.5, h=3.0, look_y=1.0, dur=9):
    inf = info_statis(jenis, idx)
    if not inf:
        seg_mulai(nama)
        seg_selesai(nama, {"gagal": "statis tidak ditemukan: %s[%d]" % (jenis, idx)})
        return
    x, z, yaw = inf["x"], inf["z"], inf["yaw"]
    base = yaw + 2.5
    pts = []
    for f in (0.0, 0.5, 1.0):
        a = base + (f - 0.5) * 1.15
        pts.append([x + r * math.sin(a), h, z + r * math.cos(a)])
    look = [x, look_y, z]
    jalankan_legs(nama, dur, [
        (pts[0], look, pts[1], look, 0, 0.5),
        (pts[1], look, pts[2], look, 0.5, 1),
    ])
    events[nama]["info"].update({"jenis": jenis, "idx": idx, "pos": [x, z], "yaw": yaw})


def shot_ikut_statis(nama, jenis, idx, off, look, lerp, dur):
    log("ikut:", ev("window.__ikutStatis('%s', %d, %s, %s, %s)" % (jenis, idx, json.dumps(off), json.dumps(look), lerp)))
    seg_mulai(nama)
    t0 = time.time()
    while time.time() - t0 < dur:
        poll(0.3)
    seg_selesai(nama, {"dur": dur, "jenis": jenis, "idx": idx})


# ================= MODE RECON =================
if MODE == "recon":
    log("RECON: poll 120 dtk...")
    t0 = time.time()
    awal = dict(POS)
    while time.time() - t0 < 120:
        poll(0.5)
    gerak = {}
    for k, (x, z, t) in POS.items():
        gerak[k] = KEC.get(k, 0)
    hasil = {"registrasi": REG, "statis": STAT, "webgl": gl,
             "dwell": DWELL_LOG, "cluster_halte": cluster_halte(),
             "kec_terakhir": {k: round(v, 2) for k, v in gerak.items()},
             "posisi_terakhir": {k: [round(v[0], 1), round(v[1], 1)] for k, v in POS.items()}}
    json.dump(hasil, open(os.path.join(BASE, "recon.json"), "w"), indent=1)
    log("RECON selesai: dwell=%d cluster=%s" % (len(DWELL_LOG), json.dumps(hasil["cluster_halte"])))
    print("RECON_DONE")
    sys.exit(0)

# ================= MODE PROBE2 =================
if MODE == "probe2":
    jalankan_legs("prob_d1", 7, [
        ([150, 95, 1180], [7, 0, 420], [70, 50, 760], [7, 2, 430], 0, 0.55),
        ([70, 50, 760], [7, 2, 430], [20, 10, 505], [7, 2, 300], 0.55, 1),
    ])
    poll(0.5); poll(0.5); poll(0.5)
    pol_i = next((i for i in range(len(STAT.get("polisi", []))) if KEC.get("s_polisi%d" % i, 0) > 1.0), 0)
    pol_park_i = min(range(len(STAT.get("polisi", []))),
                     key=lambda i: abs(STAT["polisi"][i]["x"] + 962) + abs(STAT["polisi"][i]["z"] + 1033), default=0) \
        if STAT.get("polisi") else 0
    shot_ikut_statis("prob_pol2", "polisi", pol_i, [7.5, 2.6, 9.5], [0, 1.2, 0], 0.35, 7)
    bi = next((i for i in range(REG.get("bus", 0)) if KEC.get("b%d" % i, 0) > 1.0), 0)
    log("ikut bus probe2:", ev("window.__ikutBus(%d, [0, 2.15, -4.5], [0, 1.25, 6], 1)" % bi))
    seg_mulai("prob_bd2")
    t0 = time.time()
    while time.time() - t0 < 7:
        poll(0.3)
    seg_selesai("prob_bd2", {"dur": 7, "bus": bi})
    jalankan_legs("prob_kb2", 6, [([350, 10.5, 939.8], [395, 10.2, 931.2], [350, 10.5, 939.8], [395, 10.2, 931.2], 0, 1)])
    print("PROBE2_DONE", json.dumps(seg_count))
    sys.exit(0)

# ================= MODE PROBE =================
if MODE == "probe":
    # polisi bergerak pertama
    poll(0.5); poll(0.5); poll(0.5)
    pol_i = 0
    for i in range(len(STAT.get("polisi", []))):
        if KEC.get("s_polisi%d" % i, 0) > 1.0:
            pol_i = i
            break
    shot_ikut_statis("prob_pol", "polisi", pol_i, [7.5, 2.6, 9.5], [0, 1.2, 0], 0.35, 6)
    # interior bus (offset KT teruji)
    bi = next((i for i in range(REG.get("bus", 0)) if KEC.get("b%d" % i, 0) > 1.0), 0)
    log("ikut bus probe:", ev("window.__ikutBus(%d, [0.55, 2.05, -3.9], [-0.2, 1.35, 6], 1)" % bi))
    seg_mulai("prob_bd")
    t0 = time.time()
    while time.time() - t0 < 6:
        poll(0.3)
    seg_selesai("prob_bd", {"dur": 6, "bus": bi})
    # interior KRL (offset KT)
    log("ikut krl probe:", ev("window.__ikutKrl(0, 1, [-4.5, 2.35, 0], [9, 1.8, 0], 1)"))
    seg_mulai("prob_kd")
    t0 = time.time()
    while time.time() - t0 < 6:
        poll(0.3)
    seg_selesai("prob_kd", {"dur": 6})
    # bogie cam statis dekat Stasiun Merdu
    jalankan_legs("prob_kb", 5, [([356, 1.4, 939.5], [390, 0.7, 930.8], [356, 1.4, 939.5], [390, 0.7, 930.8], 0, 1)])
    # orbit sedan pajangan
    if STAT.get("sedan"):
        shot_orbit("prob_sed", "sedan", 0, r=8.5, h=3.0, look_y=0.9, dur=5)
    print("PROBE_DONE", json.dumps(seg_count))
    sys.exit(0)

# ================= MODE FULL =================
if any(s in SHOTS for s in ("bl", "bd")):
    log("recon halte 110 dtk...")
    t0 = time.time()
    while time.time() - t0 < 110:
        poll(0.5)
    CLUSTERS = cluster_halte()
    log("cluster halte:", json.dumps(CLUSTERS))
    json.dump(CLUSTERS, open(os.path.join(BASE, "clusters.json"), "w"))
else:
    CLUSTERS = []

BUS_TARGET = [None]


def pilih_bus_bergerak():
    for i in range(REG.get("bus", 0)):
        if KEC.get("b%d" % i, 0) > 1.5:
            return i
    return 0


def shot_bus(nama, interior, timeout=320, max_kand=3):
    if BUS_TARGET[0] is None:
        BUS_TARGET[0] = pilih_bus_bergerak()
    bi = BUS_TARGET[0]
    kunci = "b%d" % bi
    if interior:
        ev("window.__ikutBus(%d, [0, 2.5, -1.5], [0, 1.05, 6], 1)" % bi)
    else:
        ev("window.__ikutBus(%d, [8.5, 2.9, 10.5], [0, 1.5, 0.5], 0.4)" % bi)
    seg_mulai(nama)
    t_seg = seg_t0[0]
    hasil = {"bus": bi, "interior": interior, "kandidat": []}
    t_batas = time.time() + timeout
    while time.time() < t_batas and len(hasil["kandidat"]) < max_kand:
        def cari_dwell(kini, t):
            d = DWELL.get(kunci)
            if d and t - d["mulai"] >= 2.0:
                return d
            return None

        d = tunggu_sampai(cari_dwell, max(10, t_batas - time.time()))
        if d is None:
            break
        mulai_rel = d["mulai"] - t_seg
        pos_d = (d["x"], d["z"])

        def dwell_selesai(kini, t):
            return kunci not in DWELL and KEC.get(kunci, 9) > 1.2

        tunggu_sampai(dwell_selesai, 40)
        akhir_rel = time.time() - t_seg
        dur_d = akhir_rel - mulai_rel
        utama = dekat_halte(pos_d[0], pos_d[1], CLUSTERS) or 5.0 <= dur_d <= 10.5
        hasil["kandidat"].append({"mulai_rel": round(mulai_rel, 2), "akhir_rel": round(akhir_rel, 2),
                                  "pos": [round(pos_d[0], 1), round(pos_d[1], 1)],
                                  "dur": round(dur_d, 2), "utama": bool(utama)})
        log("%s kandidat dwell: %s" % (nama, json.dumps(hasil["kandidat"][-1])))
        if utama:
            break
    if hasil["kandidat"]:
        u = next((c for c in hasil["kandidat"] if c["utama"]), hasil["kandidat"][-1])
        hasil["dwell_mulai_rel"] = u["mulai_rel"]
        hasil["dwell_akhir_rel"] = u["akhir_rel"]
        hasil["dwell_pos"] = u["pos"]
    else:
        hasil["gagal"] = "tidak ada dwell sama sekali"
    t_ekor = time.time()
    while time.time() - t_ekor < 7:
        poll(0.3)
    hasil["rekam_akhir_rel"] = round(time.time() - t_seg, 2)
    seg_selesai(nama, hasil)
    return hasil


def kecepatan_kereta(ti):
    return min(KEC.get("k%d" % (ti * 10 + ci), 9) for ci in range(4))


def kereta_dekat_stasiun(idx_st, maks=95):
    sx, sz = STASIUN_POS[idx_st]
    for ti in range(REG.get("krl", 0)):
        for ci in range(4):
            k = "k%d" % (ti * 10 + ci)
            if k in POS:
                x, z, _ = POS[k]
                if ((x - sx) ** 2 + (z - sz) ** 2) ** 0.5 < maks and KEC.get(k, 9) < 0.6:
                    return ti
    return None


def shot_krl_stasiun(nama, idx_st, cam, look, timeout=380):
    ev("window.__setLegs(%s)" % json.dumps(
        [{"t0": 0, "t1": 99999, "p1": list(cam), "l1": list(look), "p2": list(cam), "l2": list(look)}]))
    ev("window.__startAnim()")

    def arm(kini, t):
        sx, sz = STASIUN_POS[idx_st]
        for k, (x, z) in kini.items():
            if k.startswith("k") and ((x - sx) ** 2 + (z - sz) ** 2) ** 0.5 < 330:
                return True
        return False

    tunggu_sampai(arm, timeout)
    seg_mulai(nama)
    t_seg = seg_t0[0]
    hasil = {"stasiun": idx_st}

    def dwell_ketemu(kini, t):
        ti = kereta_dekat_stasiun(idx_st)
        return ti if ti is not None else None

    ti = tunggu_sampai(dwell_ketemu, 180)
    if ti is None:
        hasil["gagal"] = "tidak ada dwell stasiun"
        seg_selesai(nama, hasil)
        return hasil
    hasil["kereta"] = ti
    hasil["dwell_mulai_rel"] = round(time.time() - t_seg, 2)

    def pergi(kini, t):
        return kecepatan_kereta(ti) > 1.5

    tunggu_sampai(pergi, 60)
    hasil["dwell_akhir_rel"] = round(time.time() - t_seg, 2)
    t_ekor = time.time()
    while time.time() - t_ekor < 5:
        poll(0.3)
    hasil["rekam_akhir_rel"] = round(time.time() - t_seg, 2)
    seg_selesai(nama, hasil)
    return hasil


def shot_bogie(timeout=420):
    cam, look = (350, 10.5, 939.8), (395, 10.2, 931.2)
    ev("window.__setLegs(%s)" % json.dumps(
        [{"t0": 0, "t1": 99999, "p1": list(cam), "l1": list(look), "p2": list(cam), "l2": list(look)}]))
    ev("window.__startAnim()")
    sx, sz = STASIUN_POS[0]

    def arm(kini, t):
        for k, (x, z) in kini.items():
            if k.startswith("k") and ((x - sx) ** 2 + (z - sz) ** 2) ** 0.5 < 330:
                return True
        return False

    tunggu_sampai(arm, timeout)
    seg_mulai("kb")
    t_seg = seg_t0[0]
    hasil = {}

    def dwell_ketemu(kini, t):
        ti = kereta_dekat_stasiun(0)
        return ti if ti is not None else None

    ti = tunggu_sampai(dwell_ketemu, 180)
    if ti is None:
        hasil["gagal"] = "tidak ada dwell stasiun"
        seg_selesai("kb", hasil)
        return hasil
    hasil["kereta"] = ti
    hasil["dwell_mulai_rel"] = round(time.time() - t_seg, 2)

    def pergi(kini, t):
        return kecepatan_kereta(ti) > 1.5

    tunggu_sampai(pergi, 60)
    hasil["dwell_akhir_rel"] = round(time.time() - t_seg, 2)
    t_ekor = time.time()
    while time.time() - t_ekor < 4:
        poll(0.3)
    hasil["rekam_akhir_rel"] = round(time.time() - t_seg, 2)
    seg_selesai("kb", hasil)
    return hasil


def shot_krl_dalam(timeout=380):
    def dwell_merdu(kini, t):
        ti = kereta_dekat_stasiun(0)
        return ti if ti is not None else None

    ti = tunggu_sampai(dwell_merdu, timeout)
    if ti is None:
        seg_mulai("kd")
        seg_selesai("kd", {"gagal": "tidak ada dwell Merdu"})
        return {"gagal": "timeout"}
    ev("window.__ikutKrl(%d, 1, [-4.5, 2.35, 0], [9, 1.8, 0], 1)" % ti)
    seg_mulai("kd")
    t_seg = seg_t0[0]
    hasil = {"kereta": ti, "dwell_mulai_rel": 0.0}

    def pergi(kini, t):
        return kecepatan_kereta(ti) > 1.5

    tunggu_sampai(pergi, 90)
    hasil["berangkat_rel"] = round(time.time() - t_seg, 2)
    t_ekor = time.time()
    while time.time() - t_ekor < 24:
        poll(0.3)
    hasil["rekam_akhir_rel"] = round(time.time() - t_seg, 2)
    seg_selesai("kd", hasil)
    return hasil


for seg in SHOTS:
    log("=== segmen %s ===" % seg)
    if seg == "d1":
        jalankan_legs("d1", 13, [
            ([150, 95, 1180], [7, 0, 420], [70, 50, 760], [7, 2, 430], 0, 0.55),
            ([70, 50, 760], [7, 2, 430], [20, 10, 505], [7, 2, 300], 0.55, 1),
        ])
    elif seg == "bl":
        # kamera statis di halte koridor z=-584.5 (bus berhenti di -94.9,-584.5):
        # follow eksterior bus gagal berulang kali di mode full — jalur animator pasti.
        jalankan_legs("bl", 45, [
            ([-76, 3.4, -567], [-97, 1.8, -587], [-76, 3.4, -567], [-97, 1.8, -587], 0, 1),
        ])
    elif seg == "blfollow":
        shot_bus("blfollow", interior=False)
    elif seg == "bd":
        shot_bus("bd", interior=True)
    elif seg == "kl":
        shot_krl_stasiun("kl", 0, (350, 11.6, 937.3), (398, 10.6, 932.5))
    elif seg == "kb":
        shot_bogie()
    elif seg == "kd":
        shot_krl_dalam()
    elif seg == "pol":
        # orbit LEBAR baris 4 mobil polisi parkir (pusat baris -959,-1033):
        # orbit rapat menabrak mobil tetangga (celah antar mobil cuma 6 m).
        cx, cz = -959.0, -1033.0
        a0, a1 = 2.5 - 0.575, 2.5 + 0.575
        jalankan_legs("pol", 10, [
            ([cx + 12 * math.sin(a0), 4.5, cz + 12 * math.cos(a0)], [cx, 1.2, cz],
             [cx + 12 * math.sin(a1), 4.5, cz + 12 * math.cos(a1)], [cx, 1.2, cz], 0, 1),
        ])
    elif seg == "sed":
        # sedan pajangan terdekat ke plaza selatan (-34, 85.3)
        cand = STAT.get("sedan", [])
        idx = min(range(len(cand)), key=lambda i: (cand[i]["x"] + 34) ** 2 + (cand[i]["z"] - 85.3) ** 2) if cand else 0
        shot_orbit("sed", "sedan", idx, r=8.5, h=3.0, look_y=0.9, dur=10)
    elif seg == "jip":
        if STAT.get("jip"):
            shot_orbit("jip", "jip", 0, r=11.5, h=3.2, look_y=1.1, dur=9)
        else:
            seg_mulai("jip"); seg_selesai("jip", {"gagal": "jip tidak ditemukan"})
    elif seg == "amb":
        if STAT.get("ambulans"):
            shot_orbit("amb", "ambulans", 0, r=8.5, h=3.0, look_y=1.2, dur=9)
        else:
            seg_mulai("amb"); seg_selesai("amb", {"gagal": "ambulans tidak ditemukan"})
    elif seg == "boks":
        if STAT.get("boks"):
            shot_orbit("boks", "boks", 0, r=10.5, h=3.4, look_y=1.5, dur=9)
        else:
            seg_mulai("boks"); seg_selesai("boks", {"gagal": "truk boks tidak ditemukan"})
    elif seg == "bak":
        if STAT.get("bak"):
            shot_orbit("bak", "bak", 0, r=13, h=4.2, look_y=1.5, dur=9)
        else:
            seg_mulai("bak"); seg_selesai("bak", {"gagal": "truk bak tidak ditemukan di dunia"})
    elif seg == "terpal":
        # tembakan lebar statis halaman logistik gedung kaca dari jarak aman:
        # orbit dekat berulang kali menempel ke bodi truk (akar klon bukan pusat truk).
        jalankan_legs("terpal", 9, [
            ([1000, 13, -958], [1046, 1, -1022], [1000, 13, -958], [1046, 1, -1022], 0, 1),
        ])
    elif seg == "mot":
        if STAT.get("motor"):
            inf = info_statis("motor", 0)
            fx, fz = math.sin(inf["yaw"]), math.cos(inf["yaw"])
            jalankan_legs("mot", 9, [
                ([inf["x"] + fx * 8 + 2.5, 1.8, inf["z"] + fz * 8], [inf["x"], 0.7, inf["z"]],
                 [inf["x"] + fx * 3.2 + 1.2, 1.15, inf["z"] + fz * 3.2], [inf["x"], 0.7, inf["z"]], 0, 1),
            ])
            events["mot"]["info"].update({"pos": [inf["x"], inf["z"]]})
        else:
            seg_mulai("mot"); seg_selesai("mot", {"gagal": "motor tidak ditemukan"})
    elif seg == "bec":
        if STAT.get("becak"):
            shot_orbit("bec", "becak", 0, r=6, h=2.2, look_y=1.0, dur=9)
        else:
            seg_mulai("bec"); seg_selesai("bec", {"gagal": "becak tidak ditemukan"})
    elif seg == "p7":
        ev("localStorage.setItem('pinarak_waktu','senja')")
        try:
            cmd("Page.stopScreencast")
        except Exception:
            pass
        cmd("Page.reload")
        if not tunggu_kota():
            sys.exit(3)
        ev(CSS_HOOK)
        log("fungsi ulang:", ev(FUNGSI))
        cmd("Page.startScreencast", format="jpeg", quality=88, maxWidth=720, maxHeight=1280, everyNthFrame=1)
        pompa(1.0)
        jalankan_legs("p7", 13, [
            ([210, 85, 430], [7, 12, -10], [120, 45, 235], [7, 12, -20], 0, 0.55),
            ([120, 45, 235], [7, 12, -20], [55, 22, 110], [7, 13, -34], 0.55, 1),
        ])

try:
    cmd("Page.stopScreencast")
except Exception:
    pass
json.dump(events, open(os.path.join(BASE, "events.json"), "w"), indent=1)
try:
    urllib.request.urlopen(CDP + "/json/close/" + tab["id"], timeout=10)
except Exception:
    pass
print("CAPTURE_DONE", json.dumps(seg_count))
log("CAPTURE_DONE", json.dumps(seg_count))
