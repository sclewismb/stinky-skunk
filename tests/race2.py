"""Checks two-player split-screen races: python tests/race2.py"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(n, c, x=''):
    print('ok  ' if c else 'FAIL', n, x); c or bad.append(n)
SAVE = {'lvl': 3, 'coins': 10, 'duo': 1, 'own': ['cape', 'cap'], 'wear': {'hat': 'cap', 'face': '', 'body': '', 'fur': 'blue', 'who': 'brooks'}, 'other': {'hat': '', 'face': '', 'body': 'cape', 'fur': 'green', 'who': 'dadda'}}
# A whole race without waiting: gap is how far behind the second driver is held back at the start
SIM = """([k,slow])=>{__g.trk=k;__g.go('race');const R=__g.S.race,r=__g.r;r.load=0;let n=0;while(n++<12000&&!r.seats.every(q=>q.end)){if(n%90===0)R.key(n%180?' ':'w');if(slow&&n<900)r.seats[0].p.v*=.97;R.up(1/60)}
  const s=r.seats;return{pl:s.map(q=>q.pl),end:s.every(q=>q.end>0),sec:Math.round(n/60),gap:Math.round(Math.abs(s[0].p.d-s[1].p.d))}}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name, w, h in [('sideways', 1024, 768), ('upright', 768, 1024)]:
        x = b.new_context(viewport={'width': w, 'height': h}, has_touch=True); c = x.new_page(); er = []; c.on('pageerror', lambda e: er.append(e.stack))
        c.add_init_script("if(!sessionStorage.z){sessionStorage.z=1;localStorage.setItem('stinky-skunk',%s)}" % json.dumps(json.dumps(SAVE)))
        c.goto((Path(__file__).parent.parent / 'index.html').as_uri()); c.wait_for_timeout(1200)
        a = [c.evaluate(SIM, [k, s]) for k in range(5) for s in (0, 1)]
        ok(name + ': both always finish, in different places', all(q['end'] and q['pl'][0] != q['pl'][1] for q in a), [(q['pl'], q['sec']) for q in a])
        ok(name + ': a slow start can be caught up', all(q['gap'] < 4500 for q in a), [q['gap'] for q in a])
        s = c.evaluate('__g.sv()'); ok(name + ': clothes and names not mixed up', s['wear'] == SAVE['wear'] and s['other'] == SAVE['other'])
        kept = c.evaluate("JSON.parse(localStorage.getItem('stinky-skunk'))"); ok(name + ': saved copy not mixed up', kept['wear'] == SAVE['wear'] and kept['other'] == SAVE['other'] and kept['coins'] > 10)
        c.evaluate("__g.trk=0;__g.go('race')"); c.wait_for_function('__g.r.n<=0', timeout=20000); c.wait_for_timeout(400)
        c.evaluate("__g.r.it.length=0;__g.r.riv.forEach(a=>a.d+=4000);__g.r.seats.forEach((q,i)=>{q.p.x=0;q.p.d=2000+i*900})"); c.wait_for_timeout(1500) # up to speed
        c.evaluate("__g.r.seats.forEach(q=>q.p.x=0)")
        land = w > h; V = [(0, 0), (w / 2, 0)] if land else [(0, 0), (0, h / 2)]; vw, vh = (w / 2, h) if land else (w, h / 2)
        t = x.new_cdp_session(c); L = {'x': V[0][0] + vw * .12, 'y': V[0][1] + vh * .7, 'id': 1}; R = {'x': V[1][0] + vw * .88, 'y': V[1][1] + vh * .7, 'id': 2}
        X = lambda: c.evaluate('__g.r.seats.map(q=>q.p.x)'); x0 = X(); t.send('Input.dispatchTouchEvent', {'type': 'touchStart', 'touchPoints': [L, R]}); c.wait_for_timeout(900); x1 = X()
        ok(name + ': two fingers steer two karts', x1[0] < x0[0] - 25 and x1[1] > x0[1] + 25, [round(v) for v in x0 + x1])
        t.send('Input.dispatchTouchEvent', {'type': 'touchEnd', 'touchPoints': []}); c.wait_for_timeout(80)
        c.evaluate("__g.r.seats.forEach(q=>q.gear='soda')"); c.wait_for_function("__g.B.filter(b=>Math.abs(b.w-b.h)<1).length===2"); btn = c.evaluate("__g.B.filter(b=>Math.abs(b.w-b.h)<1).map(b=>[b.x+b.w/2,b.y+b.h/2])")
        W = c.evaluate("Math.min(innerWidth/400,innerHeight/700)")
        c.touchscreen.tap(btn[1][0] * W, btn[1][1] * W); c.wait_for_timeout(150); g = c.evaluate("__g.r.seats.map(q=>[q.gear,q.p.boost>0])"); ok(name + ': the button only works for its own half', g[0][0] == 'soda' and g[1] == ['', True], g)
        c.keyboard.press('w'); c.wait_for_timeout(100); ok(name + ': W and Space work too', c.evaluate("__g.r.seats[0].gear===''"))
        z = c.evaluate("""()=>{const R=__g.S.race,r=__g.r,[a,b]=r.seats;r.it.length=0;for(const q of [a,b]){q.p.boost=q.p.sh=q.p.spin=0;q.gear='';q.p.x=0}a.p.d=5000;b.p.d=4650;a.gear='banana';R.key('w');let hit=[0,0];for(let i=0;i<60;i++){a.p.x=b.p.x=0;R.up(1/60);hit=[hit[0]||a.p.spin>0,hit[1]||b.p.spin>0]}return hit}""")
        ok(name + ": Brooks's banana spins Dadda, not Brooks", z == [0, True] or z == [False, True], z)
        z = c.evaluate("""()=>{const R=__g.S.race,r=__g.r,[a,b]=r.seats,go=sh=>{r.rk.length=r.it.length=0;r.riv.forEach(q=>q.d=100);a.p.d=5000;b.p.d=5600;a.p.x=b.p.x=0;a.p.spin=b.p.spin=0;b.p.sh=sh;a.gear='rocket';R.key('w');let h=[0,0];for(let i=0;i<120;i++){R.up(1/60);h=[h[0]||+(a.p.spin>0),h[1]||+(b.p.spin>0)]}return h.join('')};return[go(0),go(9)]}""")
        ok(name + ": Brooks's rocket gets Dadda, and a shield blocks it", z == ['01', '00'], z)
        c.set_viewport_size({'width': h, 'height': w}); c.wait_for_timeout(500); v = c.evaluate("__g.r.seats.map(q=>[Math.round(q.v.x),Math.round(q.v.y)])"); ok(name + ': turning the tablet keeps racing', v[1] != [0, 0] and (v[1][0] == 0) == land, v)
        c.evaluate("__g.r.seats.forEach(q=>q.p.d=19200*3-200)"); c.wait_for_timeout(2600); e = c.evaluate("[__g.r.seats.every(q=>q.end>0),__g.B.length]"); ok(name + ': finish shows the buttons', e[0] and e[1] >= 4, e)
        c.evaluate("__g.sv().duo=0;__g.go('race')"); c.wait_for_timeout(600); ok(name + ': one player still works after', c.evaluate("!__g.r.seats&&__g.r.riv.length===5"))
        ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('Failed:', bad or 'none'); sys.exit(bool(bad))
