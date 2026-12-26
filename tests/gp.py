"""Checks the Grand Prix: python tests/gp.py [one|two]"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x); v or bad.append(n)
# Whole races as fast as the computer can go, on the real rules. how: good, wild or none
FAST = """([how,cups])=>{const R=__g.S.race,out=[],h=R.held;for(let k=0;k<cups;k++){delete __g.sv().gp;__g.go('karts');__g.B.length=0;__g.S.karts.draw();const press=()=>__g.B.find(b=>b.h===62&&b.y===150).fn();press();const pl=[];
  for(let i=0;i<5;i++){const r=__g.r;r.load=0;let n=0;const tr=__g.trk;R.held=()=>{const p=__g.r.p;return how==='none'?0:how==='wild'?((n/40|0)%3)-1:p.x>45?-1:p.x<-45?1:0};
    const Q=r.seats||[r];while(!r.done&&n++<12000){R.up(1/60);if(how==='good'&&!r.seats&&r.gear)R.use()}
    pl.push(Q.map(q=>q.pl).join());if(i<4){__g.S.scores.init();__g.B.length=0;__g.S.scores.draw();__g.B.find(b=>b.main).fn()}}
  const G=__g.sv().gp,pts={...G.pts},i=G.i;__g.go('cup');out.push({pl,pts,i,win:__g.m.win})}R.held=h;return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in sys.argv[1:] or ['one', 'two']:
        duo = name == 'two'; er = []; x = b.new_context(viewport={'width': 1024, 'height': 768} if duo else {'width': 390, 'height': 760}, has_touch=True)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'duo': int(duo)})))
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(900); g = c.evaluate
        ok(name + ': an old save starts with no trophies', g('__g.sv().cups.join()') == '0,0,0,0')
        n = 0; total = 33 if duo else 36
        for how in ['good', 'none'] if duo else ['good', 'wild', 'none']:
            o = g(FAST, [how, 2 if duo else 4]); n += len(o) * (2 if duo else 1)
            ok(f'{name}: {how} driver finishes every cup, points add up', all(q['i'] == 5 and sum(q['pts'].values()) == 5 * total for q in o), [q['pl'] for q in o])
            ok(f'{name}: {how} driver always gets a trophy', all(len(q['win']) == (2 if duo else 1) for q in o), [[w[1] + 1 for w in q['win']] for q in o])
            if how == 'good' and not duo: ok('one: good driving wins cups', sum(q['win'][0][1] == 0 for q in o) >= 3)
            if how == 'none' and not duo: ok('one: doing nothing does not always win', sum(q['win'][0][1] == 0 for q in o) < 4)
        s = g("[__g.sv().cups.reduce((a,b)=>a+b),JSON.parse(localStorage['stinky-skunk']).cups.join()===__g.sv().cups.join(),__g.sv().gp===undefined]"); ok(name + ': trophies are counted and saved', s == [n, True, True], s)
        # one race, then close the game and carry on
        press = lambda: g("__g.B.find(b=>b.h===62&&b.y===150).fn()")
        fin = lambda: (g("()=>{const r=__g.r;r.load=0;r.n=0;(r.seats||[r]).forEach((q,j)=>q.p.d=19200*3-60-j*30)}"), c.wait_for_function('__g.r.done&&(__g.r.seats||[__g.r]).every(q=>q.end>1)', timeout=9000), c.wait_for_timeout(150))
        g("__g.go('karts')"); c.wait_for_timeout(300); press(); c.wait_for_timeout(300); fin()
        k = g("Math.min(innerWidth/400,innerHeight/700)"); q = g("(()=>{const b=__g.B.find(b=>b.main);return[b.x+b.w/2,b.y+b.h/2]})()"); c.touchscreen.tap(q[0] * k, q[1] * k); c.wait_for_timeout(2600)
        ok(name + ': the Scores button opens the points', g("__g.scene") == 'scores'); c.screenshot(path=str(SHOTS / f'gp-scores-{name}.png'))
        c.reload(); c.wait_for_timeout(900); g("__g.go('karts')"); c.wait_for_timeout(300); ok(name + ': closing the game keeps the Grand Prix', g("__g.sv().gp&&__g.sv().gp.i===1"))
        g("__g.B.filter(b=>b.x===__g.B.find(b=>b.h===62&&b.y===150).x&&b.y>200)[0].fn()"); c.wait_for_timeout(300); g("()=>{const r=__g.r;r.load=0;r.n=0;(r.seats||[r]).forEach((q,j)=>q.p.d=19200*3-60-j*30)}"); c.wait_for_function('(__g.r.seats||[__g.r]).every(q=>q.end>1)', timeout=9000)
        ok(name + ': a single race in between does not count', g("__g.sv().gp.i===1&&!__g.r.done"))
        g("__g.go('karts')"); c.wait_for_timeout(300); press(); c.wait_for_timeout(300); ok(name + ': carries on at race 2', g("__g.scene==='race'&&__g.sv().gp.i===1&&__g.trk===1")); fin(); ok(name + ': and that one counts', g("__g.sv().gp.i===2"))
        g("__g.sv().gp.i=5;__g.go('cup')"); c.wait_for_timeout(2600); c.screenshot(path=str(SHOTS / f'gp-cup-{name}.png')); g("__g.B.find(b=>b.main).fn()"); c.wait_for_timeout(300); ok(name + ': Done goes back to the tracks', g("__g.scene") == 'karts')
        ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('Failed:', bad or 'none'); sys.exit(bool(bad))
