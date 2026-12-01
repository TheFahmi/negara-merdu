#!/usr/bin/env python3
"""Diagnostik 4: screenshot aktual tab dengan ikut polisi aktif."""
import base64, json, time, urllib.request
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
cmd("Page.enable")
print("set ikut:", ev("window.__ikutStatis('polisi', 0, [7.5, 2.6, 9.5], [0, 1.2, 0], 0.35)"))
time.sleep(2.5)
r = cmd("Page.captureScreenshot", format="jpeg", quality=70)
data = r.get("result", {}).get("data")
if data:
    open(r"C:\Users\alienware\ep10cap\diag_pol.jpg", "wb").write(base64.b64decode(data))
    print("screenshot tersimpan")
else:
    print("screenshot gagal:", json.dumps(r)[:200])
print("posisi polisi0:", ev("JSON.stringify((function(){var o=window.__statis.polisi[0];var v=new THREE.Vector3();o.getWorldPosition(v);return [Math.round(v.x),Math.round(v.y),Math.round(v.z)];})())"))
print("lepas:", ev("window.__lepasIkut()"))
