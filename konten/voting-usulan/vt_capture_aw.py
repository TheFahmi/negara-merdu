#!/usr/bin/env python3
"""Capture video Usulan Terbanyak Negara Merdu di ALIENWARE — resep Episode 8 (terbukti).

- Chrome headless GPU (profil vtcap-profile, port 9333) di Alienware.
- Kamera digerakkan ANIMATOR rAF di dalam halaman (wrapper render).
- Screencast mengalir bebas; frame disimpan + timestamp (meta.json).
- Kota UTUH, bayangan aktif, kualitas 'tinggi', waktu 'siang'.
- Segmen b1 (bus) & t1 (KRL) DIPICU KEJADIAN: polling posisi kendaraan
  (__posSemua) sampai bus berhenti di Hub / KRL tiba di Stasiun Merdu,
  baru merekam. Posisi selama rekam dicatat di poslog.json untuk memilih
  jendela terbaik saat rakit.
- TANPA minterpolate / setpts — resample nearest-timestamp di tahap rakit.
PROBE=1 -> semua segmen 4 dtk, segmen kejadian langsung rekam (cek framing).
Jalan di Alienware: python.exe ep7_capture_aw.py
"""
import base64, json, os, sys, time, urllib.request
import websocket

CDP = "http://127.0.0.1:9333"
BASE = r"C:\Users\alienware\vtcap"
OUTDIR = os.path.join(BASE, os.environ.get("UT_OUT", "frames").strip())
os.makedirs(OUTDIR, exist_ok=True)
LOG = open(os.path.join(BASE, "capture.log"), "a", buffering=1)
PROBE = bool(os.environ.get("PROBE"))
META_NAME = os.environ.get("UT_META", "meta.json").strip()
POSLOG_NAME = os.environ.get("UT_POSLOG", "poslog.json").strip()
SEGS = [s.strip() for s in os.environ.get("UT_SEGS", "s1,s2,s3,s4,s5").split(",")]

HUB = (463, 931)      # Hub Trans Merdu (semua koridor bus berhenti di sini)
STASIUN = (385, 931)  # Stasiun Merdu (x pusat, z as rel)

# legs: [p1, l1, p2, l2, f0, f1] — posisi & titik pandang kamera
# Rumah #49 @prat.of.adn4n = Blok 1881 Kav 24; titik pandang (63,-91)
# (pola Ep7: Kav 22 -> x=35, Kav 23 -> x=49, jadi Kav 24 -> x=63, z sama).
CFG = {
    "s1": {"dur": 9.0, "mode": "legs", "legs": [
        [[6.7, 3.4, 18], [6.7, 3.4, -25], [6.7, 3.0, 2], [6.7, 3.4, -25], 0.0, 1.0]]},
    "s2": {"dur": 9.0, "mode": "legs", "legs": [
        [[70, 3.4, 180], [77, 2.2, 161], [84, 3.4, 180], [77, 2.2, 161], 0.0, 1.0]]},
    "s3": {"dur": 9.0, "mode": "legs", "legs": [
        [[-38, 6, 96], [-35, 9, 133], [-30, 6.5, 100], [-35, 9, 133], 0.0, 1.0]]},
    "s4": {"dur": 11.0, "mode": "legs", "legs": [
        [[110, 5.5, -144], [138, 2.5, -110], [122, 4.5, -140], [146, 2.5, -110], 0.0, 1.0]]},
    "s5": {"dur": 14.0, "mode": "legs", "legs": [
        [[10, 58, -150], [60, 0, -110], [30, 62, -138], [77, 0, -91], 0.0, 1.0]]},
    "e1": {"dur": 6.0, "mode": "legs", "legs": [
        [[154, 3.4, -72], [161, 2.2, -91], [168, 3.4, -72], [161, 2.2, -91], 0.0, 1.0]]},
    "e2": {"dur": 6.0, "mode": "legs", "legs": [
        [[70, 3.4, 12], [77, 2.2, -7], [84, 3.4, 12], [77, 2.2, -7], 0.0, 1.0]]},
    "e3": {"dur": 6.0, "mode": "legs", "legs": [
        [[70, 3.4, 180], [77, 2.2, 161], [84, 3.4, 180], [77, 2.2, 161], 0.0, 1.0]]},
    "s1b": {"dur": 9.0, "mode": "legs", "legs": [
        [[6.7, 3.8, 4], [6.7, 3.2, -25], [6.7, 3.3, -13], [6.7, 3.2, -25], 0.0, 1.0]]},
}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, file=LOG, flush=True)
    print(time.strftime("%H:%M:%S"), *a, flush=True)


SISIPAN = (
    "\n;(function(){try{"
    "try{localStorage.setItem('pinarak_kualitas','tinggi');localStorage.setItem('pinarak_waktu_v2','siang');}catch(e){}"
    "window.__renderers=[];window.__fc=0;window.__errs=[];"
    "window.__anim={legs:[],t0:0,aktif:false};"
    "window.__setLegs=function(legs){window.__anim.legs=legs||[];};"
    "window.__startAnim=function(){window.__anim.t0=performance.now();window.__anim.aktif=true;};"
    "window.__stopAnim=function(){window.__anim.aktif=false;};"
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
    "        try{if(window.__anim.aktif&&camera){var t=(performance.now()-window.__anim.t0)/1000;"
    "          var ps=posePada(t);if(ps){camera.position.set(ps.p[0],ps.p[1],ps.p[2]);camera.lookAt(ps.l[0],ps.l[1],ps.l[2]);}}}catch(e){}"
    "        var out=ro(scene,camera);window.__fc++;return out;};}"
    "    return r;}"
    "  B.prototype=A.prototype;Object.setPrototypeOf(B,A);"
    "  NS.WebGLRenderer=B;window.__sisipanAktif=true;"
    "}"
    "}catch(e){(window.__errKumpul=window.__errKumpul||[]).push('sisipan: '+e.message);}})();\n"
)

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
  window.__posSemua = function(){
    var out = [];
    (window.__bus || []).forEach(function(b, i){ out.push({j:'b', i:i, x:+b.position.x.toFixed(2), z:+b.position.z.toFixed(2)}); });
    (window.__krl || []).forEach(function(k, ti){ k.userData.gerbong.forEach(function(c, ci){ out.push({j:'k', i:ti*10+ci, x:+c.position.x.toFixed(2), z:+c.position.z.toFixed(2)}); }); });
    return JSON.stringify(out);
  };
  return 'fungsi-ok';
})()
"""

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
poslog = []
seg_now = [None]
seg_t0 = [0.0]
seg_count = {}


def pompa(batas=0.2):
    ws.settimeout(batas)
    t0 = time.time()
    while True:
        try:
            m = json.loads(ws.recv())
        except Exception:
            return
        meth = m.get("method")
        if meth == "Fetch.requestPaused":
            tangani_fetch(m["params"])
        elif meth == "Page.screencastFrame":
            tangani_frame(m["params"])
        elif "id" in m:
            menunggu[m["id"]] = m
        if time.time() - t0 >= batas:
            return


def kirim(method, params):
    global mid
    mid += 1
    ws.send(json.dumps({"id": mid, "method": method, "params": params}))
    return mid


def tunggu(mid_target, timeout=300):
    t0 = time.time()
    while time.time() - t0 < timeout:
        if mid_target in menunggu:
            return menunggu.pop(mid_target)
        pompa(0.5)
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
        log("FETCH: three.min.js disisipi animator")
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


cmd("Runtime.enable")
cmd("Page.enable")
cmd("Fetch.enable", patterns=[{"urlPattern": "*three.min.js*", "requestStage": "Response"}])
cmd("Emulation.setDeviceMetricsOverride", width=720, height=1280, deviceScaleFactor=1, mobile=False)
log("navigasi...")
cmd("Page.navigate", url="https://merdu.id/")


def tunggu_kota(timeout=420):
    t0 = time.time()
    s = None
    while time.time() - t0 < timeout:
        time.sleep(2)
        s = ev("JSON.stringify({km: !!window.__kotaMassal, fc: window.__fc || 0, sisip: !!window.__sisipanAktif})")
        try:
            d = json.loads(s)
        except Exception:
            d = {}
        if d.get("km") and d.get("fc", 0) > 5:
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
log("registrasi kendaraan:", ev("window.__cariKend()"))

cmd("Page.startScreencast", format="jpeg", quality=88, maxWidth=720, maxHeight=1280, everyNthFrame=1)
pompa(1.0)

POS_TERAKHIR = {}
KEC = {}


def poll_pos(label, rel_t0):
    """Ambil posisi kendaraan, hitung kecepatan, catat ke poslog."""
    s = ev("window.__posSemua()")
    kini_t = time.time()
    try:
        daftar = json.loads(s)
    except Exception:
        daftar = []
    ringkas = []
    for d in daftar:
        k = "%s%d" % (d["j"], d["i"])
        if k in POS_TERAKHIR:
            px, pz, pt = POS_TERAKHIR[k]
            v = ((d["x"] - px) ** 2 + (d["z"] - pz) ** 2) ** 0.5 / max(0.05, kini_t - pt)
            KEC[k] = 0.55 * KEC.get(k, v) + 0.45 * v
        POS_TERAKHIR[k] = (d["x"], d["z"], kini_t)
        ringkas.append([d["j"], d["i"], d["x"], d["z"], round(KEC.get(k, 9), 2)])
    poslog.append([label, round(kini_t - rel_t0, 3), ringkas])
    return ringkas


def picu_bus(daftar):
    for j, i, x, z, v in daftar:
        if j == "b" and v < 0.5 and abs(x - HUB[0]) <= 50 and abs(z - HUB[1]) <= 16:
            return "bus%d berhenti di hub (%.0f,%.0f)" % (i, x, z)
    return None


def picu_krl(daftar):
    for j, i, x, z, v in daftar:
        if j == "k" and abs(z - STASIUN[1]) <= 9 and abs(x - STASIUN[0]) <= 70:
            return "krl gerbong %d di stasiun (%.0f,%.0f)" % (i, x, z)
    return None


def set_kamera(spec, dur):
    legs = []
    for (p1, l1, p2, l2, f0, f1) in spec["legs"]:
        legs.append({"t0": f0 * dur, "t1": f1 * dur, "p1": p1, "l1": l1, "p2": p2, "l2": l2})
    ev("window.__setLegs(%s)" % json.dumps(legs))
    ev("window.__startAnim()")


def jalankan_segmen(seg):
    spec = CFG[seg]
    mode = spec["mode"]
    dur = 4.0 if PROBE else float(spec["dur"])
    if mode.startswith("event") and not PROBE:
        # kamera dipasang dulu, lalu tunggu picu sambil pompa screencast
        set_kamera(spec, dur)
        picu = picu_bus if mode == "event_bus" else picu_krl
        t_wait = time.time()
        kena = None
        while time.time() - t_wait < float(spec["wait"]):
            daftar = poll_pos("wait_" + seg, t_wait)
            kena = picu(daftar)
            if kena:
                break
            pompa(0.1)
        log("%s picu: %s (tunggu %.1f dtk)" % (seg, kena or "TIMEOUT — rekam apa adanya", time.time() - t_wait))
    else:
        set_kamera(spec, dur)
    seg_t0[0] = time.time()
    seg_now[0] = seg  # tag SETELAH animator jalan
    while time.time() - seg_t0[0] < dur:
        if mode.startswith("event"):
            poll_pos(seg, seg_t0[0])
        pompa(0.2)
    seg_now[0] = None  # berhenti tag SEBELUM animator berhenti
    ev("window.__stopAnim()")
    pompa(0.3)
    log("%s selesai: %d frame" % (seg, seg_count.get(seg, 0)))


for seg in SEGS:
    jalankan_segmen(seg)

try:
    cmd("Page.stopScreencast")
except Exception:
    pass
json.dump(meta, open(os.path.join(BASE, META_NAME), "w"))
json.dump(poslog, open(os.path.join(BASE, POSLOG_NAME), "w"))
try:
    urllib.request.urlopen(CDP + "/json/close/" + tab["id"], timeout=10)
except Exception:
    pass
print("CAPTURE_DONE", json.dumps(seg_count))
log("CAPTURE_DONE", json.dumps(seg_count))
