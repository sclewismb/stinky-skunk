"""Checks the house you walk around in: python tests/home.py [tall|wide|flat]
Uses every single thing in every room, goes through every door, eats all the trash, then walks with a real finger."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x); v or bad.append(n)
# Start in the middle of a room, tap a thing, and see what happens
USE = """([k,i])=>{const S=__g.S.home;if(__g.scene!=='home')__g.go('home');S.enterAt(k,k==='down'?1700:440,90);const W0=__g.hm,m=__g.m,o=S.rooms[k].th[i],b=JSON.stringify(W0.on);let used=0;const f=o.f;o.f=h=>{used++;f(h)};S.walkTo(o);let n=0,wall=0;while(!used&&n++<60*20){S.up(1/60);if(!isFinite(m.x+m.y+m.d))wall++;if(k==='down'&&m.x<700&&m.d>12)wall++}o.f=f;
  const r={n:o.n||'',used,secs:+(n/60).toFixed(1),scene:__g.scene,room:__g.hm.room,wall};if(__g.scene==='home')for(let j=0;j<240;j++)S.up(1/60);return r}"""
LITTER = """()=>{const S=__g.S.home;__g.go('home');const c=__g.sv().coins,had=__g.hm.lit.length;let n=0;while(__g.hm.lit.length&&n++<60*240){const l=__g.hm.lit[0];if(__g.hm.room!==l.k)S.enterAt(l.k,400,90);__g.m.goal={x:l.x,d:l.d};S.up(1/60)}return{left:__g.hm.lit.length,coins:__g.sv().coins-c,had}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in sys.argv[1:] or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'look': 'fluffy' if name == 'wide' else 'block'})))
        if name == 'flat': x.add_init_script("HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)")
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; k = min(vw / 400, vh / 700)
        W, H = vw / k, vh / k; tap = lambda X, Y: c.touchscreen.tap(X * k, Y * k); shot = lambda n: c.screenshot(path=str(SHOTS / f'home-{n}-{name}.png')); wait = c.wait_for_timeout
        g("__g.go('pet')"); wait(600); shot('pet'); tap(min(W - 100, W / 2 + 208) + 46, 222); wait(1500); ok(name + ': My house opens from the pet screen', g("__g.scene") == 'home')
        g("__g.go('yard')"); wait(500); shot('yard'); hw = min(W * .4, 300); tap(hw - min(84, hw * .4) / 2 - 18, H * .4 - 60); wait(600); ok(name + ': and from the door in the yard', g("__g.scene") == 'home')
        # everything in the house
        to = {}
        for room in ['down', 'beda', 'bedb', 'bath']:
            rs = [g(USE, [room, i]) for i in range(g("k=>__g.S.home.rooms[k].th.length", room))]
            ok(f'{name}: all {len(rs)} things in {room} work', all(r['used'] == 1 and not r['wall'] for r in rs), [r for r in rs if r['used'] != 1 or r['wall']]); to[room] = {r['n']: (r['scene'], r['room']) for r in rs if r['n']}
        ok(name + ': tags lead to the right places', to['down']['Watch TV'][0] == 'video' and to['down']['Go outside'] == ('home', 'road') and to['down']['Eat'][0] == 'eat' and to['down']['Wash hands'][0] == 'wash' and to['beda']['Sleep'][0] == 'bed' and to['beda']['Dress up'][0] == 'closet' and to['bath']['Toilet'][0] == 'toilet' and to['bath']['Bath'][0] == 'bath', to)
        ok(name + ': every door leads somewhere and back', to['down']['Bathroom'][1] == 'bath' and to['down']["Brooks's room"][1] == 'beda' and to['down']['Butterfly room'][1] == 'bedb' and all(to[r]['Go out'][1] == 'down' for r in ['beda', 'bedb', 'bath']))
        g(USE, ['down', g("__g.S.home.rooms.down.th.findIndex(o=>o.n==='Eat')")]); X0 = g("__g.hm.x"); lv = g("[__g.sv().step,__g.sv().lvl].join()"); g("()=>{__g.S.end=.01;__g.S.eat.up(.02)}"); ok(name + ': after eating he is back at the table, same level', g("__g.scene==='home'&&__g.hm.room==='down'") and abs(g("__g.hm.x") - X0) < 2 and g("[__g.sv().step,__g.sv().lvl].join()") == lv)
        g(USE, ['bath', g("__g.S.home.rooms.bath.th.findIndex(o=>o.n==='Bath')")]); wait(200); g("()=>{__g.S.end=.01;__g.S.bath.up(.02)}"); a = g("__g.scene"); wait(300); tap(W - 84, 28); wait(300); ok(name + ': bath, then shower, then the house button goes back to the bathroom', a == 'shower' and g("__g.scene==='home'&&__g.hm.room==='bath'"))
        tap(W - 84, 28); wait(300); ok(name + ': the house button then goes to the pet screen', g("__g.scene") == 'pet'); g("__g.go('eat')"); wait(100); tap(W - 84, 28); wait(200); ok(name + ': and rooms opened from there still go back there', g("__g.scene") == 'pet')
        r = g(LITTER); ok(name + ': all the trash can be found and eaten', r['left'] == 0 and r['coins'] == r['had'] + 10, r); g("()=>{__g.go('pet');__g.go('home')}"); ok(name + ': then there is new trash next time', g("__g.hm.lit.length") == 7)
        # real fingers and keys
        g("__g.S.home.enterAt('down',1500,90)"); wait(400); cd = x.new_cdp_session(c); send = lambda t, *q: cd.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [{'x': a * k, 'y': e * k} for a, e in q]})
        send('touchStart', (W - 30, H - 60)); wait(900); x1 = g("__g.m.x"); send('touchEnd'); ok(name + ': holding the floor keeps him walking', x1 > 1640, x1); wait(1500); x2 = g("__g.m.x"); wait(300); ok(name + ': he stops soon after letting go', g("__g.m.x") == x2 and not g("__g.m.mv"))
        c.keyboard.down('ArrowLeft'); wait(500); c.keyboard.up('ArrowLeft'); ok(name + ': the arrow keys work', g("__g.m.x") < x2 - 60)
        g("__g.S.home.enterAt('down',850,120)"); wait(300); g("()=>{__g.m.goal={x:432,d:8}}"); wait(2600); ok(name + ': he climbs the stairs', g("__g.m.y") < -140 and abs(g("__g.m.x") - 432) < 5); shot('upstairs')
        for q, r0, X in [('lounge', 'down', 1350), ('kitchen', 'down', 2700), ('stairs', 'down', 760), ('brooks', 'beda', 960), ('butterfly', 'bedb', 640), ('bath', 'bath', 400)]: g(f"__g.S.home.enterAt('{r0}',{X},125)"); wait(1100); shot(q)
        # is it smooth? time between frames while walking the whole way through
        g("__g.S.home.enterAt('down',760,125)"); wait(800); d = g("()=>new Promise(res=>{const a=[];let l=performance.now();__g.m.goal={x:3300,d:125};const f=n=>{a.push(n-l);l=n;a.length<420?requestAnimationFrame(f):res(a.slice(2).sort((x,y)=>x-y))};requestAnimationFrame(f)})")
        ok(name + ': walking is smooth', d[len(d) // 2] < 25 and d[int(len(d) * .98)] < 60, [round(d[len(d) // 2]), round(d[int(len(d) * .98)]), round(d[-1])]); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL OK' if not bad else bad); sys.exit(1 if bad else 0)
