"""Checks the yard and its games: python tests/yard.py [tall|wide|flat]
Plays the gold mine, the mower, the ice machine and hockey right through, as fast as the computer can go, then checks touch."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x); v or bad.append(n)
# Every mine must have a dry way to the chest (rocks and crates can be smashed). Then a robot walks it with the real rules.
MAPS = """()=>{const S=__g.S.mine,out={n:0,bad:0};for(let k=0;k<240;k++){__g.sv().mine.lvl=1+k%12;S.init();const m=__g.m,G=m.G,T=64,c=m.th.find(o=>o.k==='chest'),s=[[2,2]],see=new Set(['2,2']);
  while(s.length){const [x,y]=s.pop();for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+b,q=X+','+Y;if(see.has(q)||!/[.o]/.test(G[Y][X]))continue;see.add(q);s.push([X,Y])}}
  out.n++;if(!see.has((c.x/T|0)+','+(c.y/T|0)))out.bad++;if(m.th.some(o=>o.k==='nug'&&G[o.y/T|0][o.x/T|0]!=='.'))out.bad++}return out}"""
WALK = """(lvl)=>{const S=__g.S.mine,V=__g.sv();V.mine.lvl=lvl;const c0=V.coins;__g.go('mine');const m=__g.m,T=64,keys=['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'],press=k=>{for(const q of keys)dispatchEvent(new KeyboardEvent(k.includes(q)?'keydown':'keyup',{key:q}))};let n=0,low=3;
  while(!m.win&&n++<60*240){if(n%6===1){const G=m.G,c=m.th.find(o=>o.k==='chest'),e=[c.x/T|0,c.y/T|0],from={},q=[e];from[e]=e;while(q.length){const [x,y]=q.shift();for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+b;if(from[[X,Y]]||!/[.o]/.test((G[Y]||[])[X]||'#'))continue;from[[X,Y]]=[x,y];q.push([X,Y])}}
      const h=[m.p.x/T|0,m.p.y/T|0],t=from[h]||h,g=t+''===h+''?[c.x,c.y]:[(t[0]+.5)*T,(t[1]+.5)*T],dx=g[0]-m.p.x,dy=g[1]-m.p.y,k=[];if(Math.abs(dx)>7)k.push(dx>0?'ArrowRight':'ArrowLeft');if(Math.abs(dy)>7)k.push(dy>0?'ArrowDown':'ArrowUp');press(k)}
    S.up(1/60);low=Math.min(low,m.hp)}press([]);return{win:!!m.win,secs:n/60|0,low,coins:V.coins-c0,lvl:V.mine.lvl,got:V.mine.got.length}}"""
CLEAN = """(k)=>{const c0=__g.sv().coins;__g.go(k);const m=__g.m,S=__g.S[k];let n=0,out=0;while(!m.end&&n++<60*400){S.up(1/60);if(!m.free(m.x,m.y)&&!m.inside(m.x,m.y,-20))out++}return{end:!!m.end,secs:n/60|0,out,tot:m.tot,done:m.n/m.tot,coins:__g.sv().coins-c0}}"""
# how: 'none' leaves the first player still, 'good' chases the puck
GAME = """([duo,how])=>{const S=__g.S.hockey;__g.go('hockey');S.start(duo);const m=__g.m,D=[];let n=0,lost=0,nan=0;const ks=['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'],K2=['w','s','a','d'],set=(K,p,i)=>{const q=m.pk.reduce((a,b)=>Math.abs(b.l-p.l)<Math.abs(a.l-p.l)?b:a),own=i?q.l>m.L/2-20:q.l<m.L/2+20,tl=own?q.l+(i?1:-1)*m.r*.3:i?m.L*.88:m.L*.12,tc=own?q.c:m.C/2+(q.c-m.C/2)*.5,dl=tl-p.l,dc=tc-p.c,want=m.land?[dc<-6,dc>6,dl<-6,dl>6]:[dl>6,dl<-6,dc<-6,dc>6];K.forEach((k,j)=>dispatchEvent(new KeyboardEvent(want[j]&&how!=='none'?'keydown':'keyup',{key:k})))};
  while(m.k==='play'&&n++<60*600){if(n%4===0){set(ks,m.pl[0],0);if(duo)set(K2,m.pl[1],1)}S.up(1/60);for(const p of m.pk){if(!isFinite(p.l+p.c+p.vl+p.vc))nan++;if(p.c<-9||p.c>m.C+9||p.l<-60||p.l>m.L+60)lost++}}[...ks,...K2].forEach(k=>dispatchEvent(new KeyboardEvent('keyup',{key:k})));return{k:m.k,s:m.s,secs:n/60|0,lost,nan,won:m.won}}"""
MON = """()=>{const S=__g.S.mine,out={all:1};for(let l=1;l<13;l++){__g.sv().mine.lvl=l;S.init();const k=new Set(__g.m.mon.map(b=>b.k));if(k.size!==3||__g.m.mon.some(b=>S.at(b.x,b.y)!=='.'))out.all=0}
  const solo=(k,dx,face,secs)=>{__g.sv().mine.lvl=1;S.init();const m=__g.m,p=m.p;for(let y=1;y<8;y++)for(let x=1;x<8;x++)m.G[y][x]='.';m.th=[];m.pit=[];m.bad=[];m.inv=0;p.x=200;p.y=260;p.a=face;const b=m.mon.find(b=>b.k===k);m.mon=[b];b.x=200+dx;b.y=260;let bones=0;for(let i=0;i<secs*60;i++){if(!face&&m.mon[0])p.x=Math.max(p.x,Math.min(p.x+2.7,m.mon[0].x-45));S.up(1/60);bones=Math.max(bones,m.fly.length)}return{hp:m.hp,left:m.mon.length,gold:m.th.filter(o=>o.k==='nug').length+m.gold,bones}};
  for(const k of['zombie','skeleton','spider']){out[k+' bonked']=solo(k,45,0,3);out[k+' from behind']=solo(k,170,Math.PI,k==='skeleton'?3.8:2.6)}return out}"""
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in sys.argv[1:] or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'look': 'fluffy' if name == 'wide' else 'block'})))
        if name == 'flat': x.add_init_script("HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)")
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; k = min(vw / 400, vh / 700)
        W, H = vw / k, vh / k; tap = lambda X, Y: c.touchscreen.tap(X * k, Y * k); shot = lambda n: c.screenshot(path=str(SHOTS / f'yard-{n}-{name}.png'))
        ok(name + ': an old save starts at mine level 1', g('__g.sv().mine.lvl===1&&__g.sv().mine.got.length===0'))
        g("__g.go('pet')"); c.wait_for_timeout(500); w = min(W - 16, 560); tap(W / 2 - w / 2 + 2 * (w - 24) / 4 + 16 + 30, H - 160); c.wait_for_timeout(1500); ok(name + ': the Yard button opens the yard', g('__g.scene') == 'yard'); shot('yard')
        d = min(W * .31, 300)
        for s, a, y in [('camp', -1, .55), ('karts', 1, .55), ('mow', -1, .765), ('hockey', 1, .765)]:
            g("__g.go('yard')"); c.wait_for_timeout(350); tap(W / 2 + a * d, H * y); c.wait_for_timeout(350); ok(f'{name}: tapping opens {s}', g('__g.scene') == s)
            tap(W - 84, 28); c.wait_for_timeout(300); ok(f'{name}: home from {s} goes to the yard', g('__g.scene') == 'yard')
        for s in ['hockey', 'mow', 'mine', 'ice', 'hockey', 'camp', 'yard']: g(f"__g.go('{s}')"); c.wait_for_timeout(250)
        n0 = g("()=>new Promise(r=>{const n=__g.B;setTimeout(()=>r(n!==__g.B),700)})"); ok(name + ': hopping quickly between games never freezes', n0 and not er, er[:1])
        r = g(MAPS); ok(name + ': every mine can be finished with dry feet', r['bad'] == 0, r); g("()=>{__g.sv().mine.got.length=0}")
        r = g(MON); ok(name + ': all three monsters are in every mine', r['all']); M3 = ['zombie', 'skeleton', 'spider']
        ok(name + ': bonking each one pops it for gold', all(r[k + ' bonked']['left'] == 0 and r[k + ' bonked']['gold'] == 4 and r[k + ' bonked']['hp'] == 3 for k in M3), r)
        ok(name + ': each one can get you from behind, for one heart at a time', all(r[k + ' from behind']['hp'] == 2 for k in M3) and r['skeleton from behind']['bones'] > 0)
        for l in [1, 2, 5, 9]:
            r = g(WALK, l); ok(f'{name}: mine level {l} finished', r['win'] and r['lvl'] == l + 1 and r['coins'] >= 10, r)
        c.wait_for_function("__g.B.some(b=>b.main)", timeout=9000); shot('treasure'); g("__g.B.find(b=>b.main).fn()"); c.wait_for_timeout(300); ok(name + ': Next level starts another', g("__g.scene==='mine'&&!__g.m.win"))
        g("()=>{const m=__g.m;m.inv=0;m.hp=1;__g.S.mine.hurt('Splat!','#7a2')}"); c.wait_for_timeout(1500); ok(name + ': no hearts left just goes back to the start', g("__g.scene==='mine'&&__g.m.hp===3&&Math.hypot(__g.m.p.x-__g.m.home.x,__g.m.p.y-__g.m.home.y)<3"))
        g("()=>{__g.sv().coins=20;__g.go('camp')}"); c.wait_for_timeout(500); g("__g.B.filter(b=>b.h===44)[2].fn()"); ok(name + ': the lamp can be bought', g("__g.sv().coins===5&&__g.sv().mine.lamp===1")); g("__g.B.filter(b=>b.h===44)[1].fn()"); ok(name + ': but not without enough gold', g("__g.sv().coins===5&&__g.sv().mine.boot===0")); shot('camp')
        for s in ['mow', 'ice']:
            r = g(CLEAN, s); ok(f'{name}: {s} finishes by itself, staying inside', r['end'] and r['out'] == 0 and r['secs'] < 240 and r['coins'] >= 20, r); c.wait_for_timeout(1700); shot(s + '-done')
        for duo, how in [(0, 'none'), (0, 'good'), (1, 'good')]:
            r = g(GAME, [duo, how]); ok(f"{name}: hockey {'two' if duo else 'one'} player, {how}: ends, puck stays in", r['k'] == 'end' and max(r['s']) == 5 and not r['lost'] and not r['nan'] and r['won'] >= 10, r)
        c.wait_for_timeout(2000); shot('hockey-end')
        # real fingers
        cd = x.new_cdp_session(c); pts = lambda *q: [{'x': a * k, 'y': e * k, 'id': i} for i, (a, e) in enumerate(q)]; send = lambda t, q: cd.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': q})
        g("__g.go('hockey')"); c.wait_for_timeout(400); g("__g.B.find(b=>b.y>300||1&&!b.main&&b.h===76).fn&&__g.B.filter(b=>b.h===76)[1].fn()"); c.wait_for_timeout(300); a, e = ([W * .2, H * .3], [W * .8, H * .75]) if name == 'wide' else ([W * .25, H * .8], [W * .75, H * .25]); send('touchStart', pts(a, e)); c.wait_for_timeout(500)
        q = g("__g.m.pl.map(p=>__g.S.hockey.place(p.l,p.c))"); ok(name + ': two fingers move two players at once', all(abs(q[i][j] - [a, e][i][j]) < 25 for i in (0, 1) for j in (0, 1)), q); shot('hockey'); send('touchEnd', [])
        for s in ['mine', 'mow', 'ice']:
            g(f"__g.go('{s}')"); c.wait_for_timeout(300); get = "(()=>{const p=__g.scene==='mine'?__g.m.p:__g.m;return[p.x,p.y]})()"; p0 = g(get); send('touchStart', pts([W / 2, H - 120])); send('touchMove', pts([W / 2 + 60, H - 120])); c.wait_for_timeout(600); p1 = g(get); shot(s); send('touchEnd', []); ok(f'{name}: the thumb stick drives {s}', p1[0] > p0[0] + 25, [round(v) for v in p0 + p1])
        c.reload(); c.wait_for_timeout(700); ok(name + ': mine progress is saved', g("__g.sv().mine.lamp===1&&__g.sv().mine.got.length>=4")); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL GOOD' if not bad else f'{len(bad)} PROBLEMS: {bad}'); sys.exit(bool(bad))
