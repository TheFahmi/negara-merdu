#!/usr/bin/env python3
"""Diagnostik 2: sensus nama objek & material di scene live merdu.id."""
import json, urllib.request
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
print(ev(r"""
JSON.stringify((function(){
  var km = window.__kotaMassal; var sc = km.grup; while (sc.parent) sc = sc.parent;
  var nama = {}, mat = {}, matPos = {};
  sc.traverse(function(o){
    if (o.name) nama[o.name] = (nama[o.name] || 0) + 1;
    if (o.isMesh && o.material && o.material.name) {
      mat[o.material.name] = (mat[o.material.name] || 0) + 1;
      if (['FlatAmbulanceRed','FlatBecakGreen','FlatBecakRed','FlatOliveDark','FlatMerduGreen'].indexOf(o.material.name) >= 0 && !matPos[o.material.name]) {
        var v = new THREE.Vector3(); o.getWorldPosition(v);
        matPos[o.material.name] = [Math.round(v.x), Math.round(v.y), Math.round(v.z)];
      }
    }
  });
  var top = Object.keys(nama).map(function(k){ return [nama[k], k]; }).sort(function(a,b){ return b[0]-a[0]; }).slice(0, 130);
  return {namaTop: top, matPos: matPos,
    matFilter: Object.keys(mat).filter(function(k){ return /Ambul|Becak|Olive|BodyPaint|MerduGreen/.test(k); }).map(function(k){ return [mat[k], k]; })};
})())
"""))
