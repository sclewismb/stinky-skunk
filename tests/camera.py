"""Checks the camera copycat with a pretend person: python tests/camera.py [block|fluffy]"""
import functools, http.server, json, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x); v or bad.append(n)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.split('?')[0] != '/': return super().do_GET()
        # the testing hook is off when hosted, so turn it on for this copy
        t = (ROOT / 'index.html').read_text(encoding='utf-8').replace("location.protocol==='file:'", 'true').encode()
        self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.send_header('Content-Length', str(len(t))); self.end_headers(); self.wfile.write(t)
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=str(ROOT))); threading.Thread(target=srv.serve_forever, daemon=True).start(); U = f'http://localhost:{srv.server_port}/'
STILL = {'L': .3, 'R': .3, 'lean': 0, 'roll': 0, 'yaw': 0, 'open': 0, 'x': 0, 'y': 0, 'show': 1}
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for look in sys.argv[1:] or ['block', 'fluffy']:
        x = b.new_context(viewport={'width': 390, 'height': 760} if look == 'block' else {'width': 1024, 'height': 768}); er = []; rq = []; x.on('request', lambda q: rq.append((q.method, q.url)))
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'look': look})))
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto(U); c.wait_for_function('navigator.serviceWorker.controller', timeout=15000); c.wait_for_timeout(500)
        g = c.evaluate; c.add_script_tag(path=str(ROOT / 'tests' / 'dummy.js')); g("__g.go('pet')"); c.wait_for_timeout(400)
        ok(look + ': camera is off to begin with, nothing asked for or fetched', g('!__g.cam&&asked.length===0') and not any('/camera/' in u for _, u in rq))
        tap = lambda: c.mouse.click(*g("(()=>{const b=__g.B.find(b=>b.w===92&&b.h===44),k=innerWidth/W0();return[(b.x+46)*k,(b.y+22)*k]})()".replace('W0()', 'Math.max(400,innerWidth/Math.min(innerWidth/400,innerHeight/700))')))
        tap(); c.wait_for_function('__g.cam&&__g.cam.count>3', timeout=20000); ok(look + ': the button turns it on, picture only, no sound', g('asked.length===1&&asked[0].audio===false'))
        def do(**k):
            g('q=>Object.assign(pose,q)', {**STILL, **k}); c.wait_for_timeout(1400); return g("(()=>{const c=__g.cam,o={};for(const k of['L','R','lean','roll','yaw','open','x','hop'])o[k]=+c[k].toFixed(2);return o})()")
        s = do(); ok(look + ': standing still', s['L'] < .7 and s['R'] < .7 and abs(s['lean']) < .1, s)
        s = do(L=3, R=3); ok(look + ': both arms up', s['L'] > 2.4 and s['R'] > 2.4, s); c.screenshot(path=str(SHOTS / f'camera-{look}-up.png'))
        s = do(L=1.57); ok(look + ': one arm out, same side as a mirror', 1.2 < s['L'] < 1.9 and s['R'] < .7, s)
        s = do(R=2.6); ok(look + ': waving the other', s['R'] > 2.1 and s['L'] < .7, s); c.screenshot(path=str(SHOTS / f'camera-{look}-wave.png'))
        s = do(lean=.3); ok(look + ': leaning', s['lean'] < -.18, s)
        s = do(roll=.4); ok(look + ': head tilt', s['roll'] < -.15, s); t = do(roll=-.4); ok(look + ': head tilt the other way', t['roll'] > .15, t)
        s = do(yaw=.4); t = do(yaw=-.4); ok(look + ': head turn', s['yaw'] < t['yaw'] - .4, [s['yaw'], t['yaw']])
        s = do(open=0); t = do(open=1); ok(look + ': mouth opens', t['open'] > s['open'] + .15, [s['open'], t['open']]); c.screenshot(path=str(SHOTS / f'camera-{look}-mouth.png'))
        s = do(x=.6); ok(look + ': stepping sideways', s['x'] < -.12, s)
        do(); g('pose.y=.22'); m = g("(async()=>{let m=0,a=performance.now();while(performance.now()-a<700){m=Math.max(m,__g.cam.hop);await new Promise(requestAnimationFrame)}return m})()"); g('pose.y=0'); ok(look + ': jumping', m > .15, round(m, 2))
        f = g("(async()=>{let n=0,k=__g.cam.count,F=__g.cam.faces,a=performance.now();const u=__g.S.pet.up;__g.S.pet.up=function(d){n++;return u.call(this,d)};while(performance.now()-a<2500){await new Promise(requestAnimationFrame)}__g.S.pet.up=u;return[Math.round(n/2.5),+((__g.cam.count-k)/2.5).toFixed(1),+((__g.cam.faces-F)/2.5).toFixed(1)]})()"); ok(look + ': stays smooth', f[0] > 25 and f[1] >= 3 and f[2] >= 3, f'{f[0]} frames, {f[1]} body looks and {f[2]} face looks a second')
        g('pose.show=0'); c.wait_for_timeout(5200); ok(look + ': nobody there is fine', g("__g.scene==='pet'&&!!__g.cam")); g('pose.show=1')
        tap(); c.wait_for_timeout(150); ok(look + ': the button turns it off, and the camera really stops', g("!__g.cam&&stream.getTracks().every(t=>t.readyState==='ended')&&!document.querySelector('video')"))
        out = [q for q in rq if q[0] != 'GET' or not q[1].startswith((U, 'data:', 'blob:'))]; ok(look + ': nothing sent anywhere', not out, out[:3])
        ok(look + ': nothing about it saved', not any(w in g("JSON.stringify(localStorage)").lower() for w in ['data:', 'camera', '"cam']))
        c.evaluate("__g.camera()"); c.wait_for_function('__g.cam&&__g.cam.on', timeout=20000); g("__g.go('closet')"); ok(look + ': leaving the screen turns it off', g("!__g.cam&&stream.getTracks().every(t=>t.readyState==='ended')")); g("__g.go('pet')")
        g("__g.camera();0"); c.wait_for_timeout(30); g("__g.camera();0"); c.wait_for_timeout(400); ok(look + ': two quick taps leave it off', g("!__g.cam&&stream.getTracks().every(t=>t.readyState==='ended')"))
        g("(()=>{const W=Worker;let n=0;window.Worker=class extends W{constructor(u){if(n++)throw Error('no');super(u)}};window.oldWorker=W;__g.camera()})()"); c.wait_for_function('__g.cam&&__g.cam.count>2', timeout=20000)
        s = do(L=3, R=3); ok(look + ': arms still work if the face helper cannot start', s['L'] > 2.4 and s['R'] > 2.4 and g('!__g.cam.faces'), s); g("window.Worker=oldWorker;__g.camera();0"); g("q=>Object.assign(pose,q)", STILL)
        g("navigator.mediaDevices.getUserMedia=()=>Promise.reject(Error('no'));__g.camera();0"); c.wait_for_timeout(300); ok(look + ': camera not allowed: no fuss', g("!__g.cam&&__g.scene==='pet'"))
        srv_off = x.set_offline(True); c.reload(); c.wait_for_timeout(1200); c.add_script_tag(content=(ROOT / 'tests' / 'dummy.js').read_text(encoding='utf-8')); g("(()=>{__g.go('pet');__g.camera()})()")
        try: c.wait_for_function('__g.cam&&__g.cam.count>2', timeout=15000); v = True
        except Exception: v = False
        ok(look + ': works with no internet after the first time', v); ok(look + ': no page errors', not er, er[:2]); x.close()
    b.close()
print('Failed:', bad or 'none'); sys.exit(bool(bad))
