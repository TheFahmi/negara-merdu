#!/usr/bin/env python3
"""Diagnostik scene merdu.id di Chrome capture ep10cap: cari node penanda GLB."""
import json, time, urllib.request
import websocket

CDP = "http://127.0.0.1:9333"
tab = None
for t in json.load(urllib.request.urlopen(CDP + "/json/list", timeout=10)):
    if t.get("type") == "page" and "merdu.id" in t.get("url", ""):
        tab = t
        break
if not tab:
    req = urllib.request.Request(CDP + "/json/new?about:blank", method="PUT")
    tab = json.load(urllib.request.urlopen(req, timeout=15))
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
print("kota:", ev("JSON.stringify({km: !!window.__kotaMassal, fc: window.__fc||0})"))
print(ev(r"""
JSON.stringify((function(){
  var km = window.__kotaMassal; var sc = km.grup; while (sc.parent) sc = sc.parent;
  var NAMES = ['BoksWall_R','BakWall_R','Door_Tailgate','StretcherBase','BenchSeat','SideSkin_L_0.7','CanvasRoof','TubSide_L','Cowl','Cross_R_V','LightBar_Red','BoksTop','CanvasRearFlap'];
  var hitung = {}, rantai = {};
  var bodypaint = 0, totalObj = 0;
  sc.traverse(function(o){
    totalObj++;
    if (o.isMesh && o.material && o.material.name === 'BodyPaint') bodypaint++;
    if (o.name && NAMES.indexOf(o.name) >= 0) {
      hitung[o.name] = (hitung[o.name] || 0) + 1;
      if (!rantai[o.name]) {
        var r = [], cur = o;
        for (var i = 0; i < 8 && cur; i++){ r.push(cur.type + ':' + (cur.name || '-')); cur = cur.parent; }
        rantai[o.name] = r.join(' < ');
      }
    }
  });
  var anak = [];
  sc.children.forEach(function(c){
    var bb = new THREE.Box3().setFromObject(c);
    var sz = bb.getSize(new THREE.Vector3());
    anak.push(c.type + ':' + (c.name || '-') + ' anak=' + c.children.length +
      ' bb=' + Math.round(sz.x) + 'x' + Math.round(sz.y) + 'x' + Math.round(sz.z));
  });
  return {totalObj: totalObj, bodypaint: bodypaint, hitung: hitung, rantai: rantai, anakScene: anak};
})())
"""))
