#!/usr/bin/env python3
"""Diagnostik 3: kenapa ikut polisi gagal — ukur tp vs posisi kamera aktual."""
import json, time, urllib.request
import websocket

CDP = "http://127.0.0.1:9333"
tab = None
for t in json.load(urllib.request.urlopen(CDP + "/json/list", timeout=10)):
    if t.get("type") == "page" and "merdu.id" in t.get("url", ""):
        tab = t
        break
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
mid = 0


def cmd(method, **params):
    global mid
    mid += 1
    ws.send(json.dumps({"id": mid, "method": method, "params": params}))
    while True:
        m = json.loads(ws.recv())
        if m.get("id") == mid:
            return m


def ev(expr):
    r = cmd("Runtime.evaluate", expression=expr, returnByValue=True)
    res = r.get("result", {})
    if "exceptionDetails" in res:
        return "EXC: " + str(res["exceptionDetails"].get("exception", {}).get("description", ""))[:300]
    return res.get("result", {}).get("value")


cmd("Runtime.enable")
print("sisipan:", ev("JSON.stringify({aktif: !!window.__sisipanAktif, ikut: !!window.__ikut, fc: window.__fc||0})"))
# tangkap kamera utama lewat render hook yang sudah ada: bungkus ulang render idx0
print(ev(r"""
(function(){
  if (!window.__rdr0) return 'tidak ada __rdr0';
  if (!window.__diagPasang) {
    window.__diagPasang = true;
    var orig = window.__rdr0.render.bind(window.__rdr0);
    window.__rdr0.render = function(scene, camera) {
      window.__diagCam = camera; window.__diagScene = scene;
      return orig(scene, camera);
    };
  }
  return 'diag terpasang';
})()
"""))
time.sleep(1.0)
print("kamera:", ev("JSON.stringify({cam: window.__diagCam ? [Math.round(window.__diagCam.position.x), Math.round(window.__diagCam.position.y), Math.round(window.__diagCam.position.z)] : null, sceneAnak: window.__diagScene ? window.__diagScene.children.length : null})"))
print("cari ulang:", ev("window.__cariKend(); window.__cariStatis(); 'ok'"))
print(ev(r"""
JSON.stringify((function(){
  var o = window.__statis.polisi[0];
  var wp = new THREE.Vector3(); o.getWorldPosition(wp);
  var tp = o.localToWorld(new THREE.Vector3(7.5, 2.6, 9.5));
  var rantai = [], cur = o;
  for (var i = 0; i < 6 && cur; i++){ rantai.push(cur.type + ':' + (cur.name || '-') + '@' + Math.round(cur.position.x) + ',' + Math.round(cur.position.y) + ',' + Math.round(cur.position.z) + ' s=' + cur.scale.x.toFixed(2)); cur = cur.parent; }
  return {wp: [Math.round(wp.x), Math.round(wp.y), Math.round(wp.z)], tp: [Math.round(tp.x), Math.round(tp.y), Math.round(tp.z)], rantai: rantai, rotY: o.rotation.y.toFixed(2)};
})())
"""))
print("set ikut:", ev("window.__ikutStatis('polisi', 0, [7.5, 2.6, 9.5], [0, 1.2, 0], 1)"))
time.sleep(1.0)
print("kamera sesudah ikut:", ev("JSON.stringify(window.__diagCam ? [Math.round(window.__diagCam.position.x), Math.round(window.__diagCam.position.y), Math.round(window.__diagCam.position.z)] : null)"))
print("lepas:", ev("window.__lepasIkut()"))
