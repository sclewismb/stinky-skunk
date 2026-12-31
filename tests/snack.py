"""Checks buying food in the kitchen: python tests/snack.py [tall|wide|flat]
Turns the arrows, buys and eats every food with a real finger, and checks coins, the free food and what is remembered."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x if not v else ''); v or bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in sys.argv[1:] or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        # (a save from before there was food to buy)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 100, 'quiet': True, 'look': 'fluffy' if name == 'wide' else 'block'})))
        if name == 'flat': x.add_init_script("HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)")
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; k = min(vw / 400, vh / 700)
        W, H = vw / k, vh / k; tap = lambda X, Y: c.touchscreen.tap(X * k, Y * k); wait = c.wait_for_timeout; scene = lambda: g("__g.scene"); coins = lambda: g("__g.sv().coins"); fed = lambda: c.wait_for_function("!__g.m.eat", timeout=8000)
        cy = H * .6; ax = min(W * .38, 230); right = lambda: tap(W / 2 + ax, cy - 6); left = lambda: tap(W / 2 - ax, cy - 6); big = lambda: tap(W / 2, cy + 137)
        # the fridge in the kitchen, and back
        g("()=>{__g.hm.room='down';__g.hm.x=2560;__g.hm.d=90;__g.go('home')}"); wait(2500); g("()=>{const S=__g.S.home;S.walkTo(S.rooms.down.th.find(o=>o.n==='Buy food'))}"); wait(1500); ok(name + ': the fridge in the kitchen opens it', scene() == 'snack', scene())
        tap(W - 84, 28); wait(400); ok(name + ': and the house button goes back to the kitchen', g("[__g.scene,__g.hm.room].join()") == 'home,down')
        g("__g.go('pet')"); wait(300); tap(W / 2 - min(W - 16, 560) * .4, H - 70); wait(400); a = scene(); tap(66, 83); wait(400); ok(name + ': Eat on the pet screen has a Buy food button', (a, scene()) == ('eat', 'snack'), [a, scene()])
        c.wait_for_function("__g.warm===0||!__g.S3", timeout=45000); n = g("__g.S.snack.all().length"); right(); wait(100); i1 = g("__g.m.i"); left(); wait(100); left(); wait(100); ok(name + ': the arrows change the food, both ways round', (i1, g("__g.m.i")) == (1, n - 1), i1); right(); wait(100)
        c.keyboard.press('ArrowRight'); wait(100); i1 = g("__g.m.i"); c.keyboard.press('ArrowLeft'); wait(100); ok(name + ': arrow keys work too', (i1, g("__g.m.i")) == (1, 0))
        # every food: buy it, eat it
        wrong = []; start = coins()
        for i in range(n):
            f = g("i=>__g.S.snack.all()[i]", i); c0 = coins(); 
            if f[2]: big(); wait(80)
            c1 = coins(); have = g("k=>__g.sv().snack.have[k]||0", f[0]); tap(W / 2, cy - 20) if i % 2 else big(); wait(80); e = g("!!__g.m.eat"); right(); wait(60); same = g("__g.m.i") == i; fed(); L = g("__g.sv().snack.ate.length")
            if not (c1 == c0 - f[2] and have == (1 if f[2] else 0) and e and same and L == i + 1 and g("k=>__g.sv().snack.have[k]||0", f[0]) == 0): wrong.append([f, c0, c1, have, e, same, L])
            if i in (1, 7): c.screenshot(path=str(SHOTS / f'snack-{i}-{name}.png'))
            right(); wait(60)
        ok(f'{name}: all {n} foods can be bought and eaten, one at a time', not wrong, wrong[:2]); ok(name + ': trying them all pays 30', coins() == start - sum(f[2] for f in g("__g.S.snack.all()")) + 30, coins()); ok(name + ': he is full', g("__g.sv().need.food") > .9)
        # no coins: nothing is taken, and the first food is free
        g("()=>{__g.sv().coins=1;__g.S.snack.turn(1)}"); wait(200); big(); wait(200); ok(name + ': with too few coins nothing is bought', coins() == 1 and not g("__g.m.eat")); c.screenshot(path=str(SHOTS / f'snack-poor-{name}.png')); left(); wait(100); big(); wait(100); ok(name + ': the banana peel is always free', bool(g("!!__g.m.eat")) and coins() == 1); fed()
        # bought but not eaten is kept
        g("()=>{__g.sv().coins=20;__g.S.snack.turn(1)}"); wait(200); big(); wait(200); g("__g.go('pet')"); c.reload(); wait(1000); ok(name + ': food he bought is still there next time', g("__g.sv().snack.have['fd-pizza']") == 1 and g("__g.sv().snack.ate.length") == n and coins() == 16)
        g("__g.go('snack')"); wait(2500); d = g("()=>new Promise(res=>{const a=[];let l=performance.now();const f=n=>{a.push(n-l);l=n;if(a.length%30===0)__g.S.snack.turn(1);a.length<300?requestAnimationFrame(f):res(a.slice(2).sort((x,y)=>x-y))};requestAnimationFrame(f)})"); ok(name + ': it is smooth', d[len(d) // 2] < 25 and d[int(len(d) * .95)] < 60, [round(d[len(d) // 2]), round(d[int(len(d) * .95)]), round(d[-1])])
        print('    frames', [round(d[len(d) // 2]), round(d[int(len(d) * .95)]), round(d[-1])]); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL OK' if not bad else bad); sys.exit(1 if bad else 0)
