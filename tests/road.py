"""Checks the road of houses: python tests/road.py [tall|wide|flat]
Uses everything on the road and in every neighbour's house, checks the surprises, gold and prize, then picks houses with a real finger."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x if not v else ''); v or bad.append(n)
PALS = ['tree', 'burg', 'boo', 'toot', 'snow', 'star']
USE = """([k,i])=>{const S=__g.S.home;if(__g.scene!=='home')__g.go('home');const o=S.rooms[k].th[i];S.enterAt(k,Math.max(60,o.x-200),90);let used=0,n=0;const f=o.f;o.f=h=>{used++;f(h)};S.walkTo(o);while(!used&&n++<60*20)S.up(1/60);o.f=f;const m=__g.m,r={n:o.n||'',u:o.u||'',used,scene:__g.scene,room:__g.hm.room};
  if(__g.scene==='home'){for(let j=0;j<330;j++){S.up(1/60);if(j%110===9){__g.B.length=0;S.draw()}}r.fin=isFinite(__g.m.x+__g.m.y+__g.m.d)}return r}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in sys.argv[1:] or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'quiet': True, 'look': 'fluffy' if name == 'wide' else 'block'})))
        if name == 'flat': x.add_init_script("HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)")
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; k = min(vw / 400, vh / 700)
        W, H = vw / k, vh / k; tap = lambda X, Y: c.touchscreen.tap(X * k, Y * k); wait = c.wait_for_timeout; at = lambda: g("[__g.scene,__g.hm.room].join()")
        g("__g.go('pet')"); wait(500); px = min(W - 100, W / 2 + 208) + 46; tap(max(8, W / 2 - 300) + 46, 376); wait(1200); ok(name + ': Our road opens from the pet screen', at() == 'home,road', at()); c.screenshot(path=str(SHOTS / f'road-{name}.png'))
        g("__g.go('pet')"); wait(300); tap(px, 222); wait(500); ok(name + ': My house still opens our house', at() == 'home,down', at())
        # every house from the little pictures at the bottom, with a real finger, then back out of the door
        g("()=>{__g.hm.room='road';__g.hm.x=1510;__g.go('home')}"); wait(400); w = min(W - 12, 620)
        for i, h in enumerate(['tree', 'burg', 'down', 'boo', 'toot', 'snow', 'star']):
            tap(W / 2 - w / 2 + w / 7 * (i + .5), H - 34)
            try: c.wait_for_function("k=>__g.hm.room===k", arg=h, timeout=6000)
            except Exception: pass
            a = at(); wait(250); r = g(USE, [h, g("k=>__g.S.home.rooms[k].th.findIndex(o=>/^Go out/.test(o.n))", h)]); ok(f'{name}: {h} can be picked, and its door goes back to the road', a == 'home,' + h and r['room'] == 'road', [a, r]); wait(100)
        # a finger on the house itself
        g("__g.S.home.enterAt('road',915,90)"); wait(400); v = g("[__g.m.v.z,__g.m.v.top,__g.m.cx]"); tap((915 - 120 - v[2]) * v[0], (-215 + v[1]) * v[0]); wait(1900); ok(name + ': tapping a house goes in', at() == 'home,burg', at())
        rs = [g(USE, ['road', i]) for i in range(g("__g.S.home.rooms.road.th.length"))]; ok(f'{name}: all {len(rs)} things on the road work', all(r['used'] == 1 and r.get('fin', 1) for r in rs), [r for r in rs if r['used'] != 1]); to = {r['n']: r['scene'] for r in rs}; ok(name + ': the garage races and the gate goes to the yard', to['Race'] == 'karts' and to['Yard'] == 'yard', to)
        # each thing driving past can be tapped
        r = g("()=>{const S=__g.S.home,o=[];S.enterAt('road',1500,90);for(let i=0;i<3;i++){let n=0;while(!(__g.m.car&&Math.abs(__g.m.car.x-1500)<20)&&n++<4000)S.up(1/60);if(!__g.m.car)break;o.push(__g.m.car.k);S.tap({x:(__g.m.car.x-__g.m.cx)*__g.m.v.z,y:(240+__g.m.v.top)*__g.m.v.z});if(!(__g.m.toots>0))o.push('no toot');n=0;while(__g.m.car&&n++<4000)S.up(1/60)}return o}"); ok(name + ': cars come past and answer a tap', sorted(r) == ['gtruck', 'icevan', 'minic'], r)
        for j, h in enumerate(PALS):
            c0 = g("__g.sv().coins"); rs = [g(USE, [h, i]) for i in range(g("k=>__g.S.home.rooms[k].th.length", h))]; us = [r['u'] for r in rs if r['u']]
            ok(f'{name}: all {len(rs)} things in {h} work', all(r['used'] == 1 and r.get('fin', 1) for r in rs), [r for r in rs if r['used'] != 1]); s = g("k=>({l:__g.sv().road[k].length,c:__g.sv().coins,o:__g.sv().own.length,w:__g.sv().road.won||0})", h)
            ok(f'{name}: {h} has {len(us)} surprises, all counted once, and pays 20', len(set(us)) == len(us) == s['l'] and s['c'] == c0 + 20, [us, s, c0]); ok(f'{name}: prize {"given" if j == 5 else "not yet"}', (s['w'], s['o']) == ((1, 1) if j == 5 else (0, 0)), s)
        c0 = g("__g.sv().coins"); g(USE, ['tree', 2]); ok(name + ': doing it again pays nothing more', g("__g.sv().coins") == c0); g("__g.go('pet')"); c.reload(); wait(1000); ok(name + ': surprises are remembered', g("__g.sv().road.star.length") > 5 and g("__g.sv().road.won") == 1)
        # an old save without a road
        g("()=>{const s=JSON.parse(localStorage['stinky-skunk']);delete s.road;localStorage['stinky-skunk']=JSON.stringify(s)}"); c.reload(); wait(1000); g("()=>{__g.hm.room='road';__g.hm.x=400;__g.go('home')}"); wait(2500); ok(name + ': an older save works', at() == 'home,road' and not er, er[:1])
        d = g("()=>new Promise(res=>{const a=[];let l=performance.now();__g.m.goal={x:3600,d:90};const f=n=>{a.push(n-l);l=n;a.length<400?requestAnimationFrame(f):res(a.slice(2).sort((x,y)=>x-y))};requestAnimationFrame(f)})"); ok(name + ': walking is smooth', d[len(d) // 2] < 25 and d[int(len(d) * .98)] < 60, [round(d[len(d) // 2]), round(d[int(len(d) * .98)]), round(d[-1])])
        print('    frames', [round(d[len(d) // 2]), round(d[int(len(d) * .98)]), round(d[-1])]); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL OK' if not bad else bad); sys.exit(1 if bad else 0)
