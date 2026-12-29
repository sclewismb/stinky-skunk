"""Checks the gold mine: python tests/mine.py [tall|wide|flat], and python tests/mine.py walk 1 17
The first checks every level's map, every bad guy, the bosses and the buttons. The second has a robot finish levels 1 to 17 with the
real rules and says how hard each one was. It takes about a minute for 17 levels, so run 1 17, 18 34 and 35 51 side by side."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x if not v or x and 'level' in n else '', flush=True); v or bad.append(n)
NO3D = "HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)"
# In every level the chest, key, stars and bad guys must be reachable with dry feet (rocks and crates can be smashed)
MAPS = """()=>{const S=__g.S.mine,V=__g.sv(),T=64,out={n:0,bad:[],kinds:{},most:0};V.mine.lvl=60;for(let l=1;l<=52;l++)for(let k=0;k<25;k++){V.mine.at=l;S.init();const m=__g.m,G=m.G,s=[[2,2]],see=new Set(['2,2']),can=o=>see.has((o.x/T|0)+','+(o.y/T|0));
  while(s.length){const [x,y]=s.pop();for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+b,q=X+','+Y;if(see.has(q)||!/[.o]/.test(G[Y][X]))continue;see.add(q);s.push([X,Y])}}
  out.n++;const j=(l-1)%5,no=w=>out.bad.push(l+' '+w);for(const o of m.th){if(/chest|key|star/.test(o.k)&&(!can(o)||G[o.y/T|0][o.x/T|0]!=='.'))no(o.k);if(o.k==='nug'&&G[o.y/T|0][o.x/T|0]!=='.')no('gold')}
  for(const b of m.mon)if(!can(b)||S.at(b.x,b.y)!=='.')no(b.k);if(j===1&&!m.th.some(o=>o.k==='key'))no('no key');if(j===2&&m.th.filter(o=>o.k==='star').length!==3)no('not 3 stars');if(j===4&&m.mon.filter(b=>b.boss).length!==1)no('no boss');if(S.open()!==(j===0))no('lock');
  for(const b of m.mon)(out.kinds[b.k]=out.kinds[b.k]||new Set()).add(l);out.most=Math.max(out.most,m.mon.length)}for(const k in out.kinds)out.kinds[k]=out.kinds[k].size;out.bad=[...new Set(out.bad)].slice(0,9);return out}"""
# One bad guy in an empty room. how: 'bonk' turns to face it, 'back' stands still looking away, 'gold' does that with gold in his pocket
SOLO = """([k,how,boss])=>{const S=__g.S.mine,V=__g.sv();V.mine.lvl=60;V.mine.pick=V.mine.heart=0;let b;for(let l=1;l<=50&&!b;l++)if(!boss||l%5===0){V.mine.at=l;for(let i=0;i<6&&!b;i++){S.init();b=__g.m.mon.find(b=>b.k===k&&!!b.boss===!!boss)}}if(!b)return{none:1};
  V.mine.at=1;S.init();const m=__g.m,p=m.p;for(let y=0;y<9;y++)for(let x=0;x<9;x++)m.G[y][x]=x%8&&y%8?'.':'#';m.th=[];m.pit=[];m.bad=[];m.vent=[];m.inv=0;p.x=230;p.y=260;m.mon=[b];b.x=how==='bonk'?290:350;b.y=260;b.c=.6;if(how==='gold')m.gold=5;let most=0,h=m.hp,n=0,shots=0,steal=0,low=9;
  while(m.mon.length&&n++<60*(boss?60:14)){const near=m.mon.filter(b=>!b.out).sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];if(how==='bonk'){if(near)p.a=Math.atan2(near.y-p.y,near.x-p.x);if(near&&Math.hypot(near.x-p.x,near.y-p.y)>52){p.x+=Math.cos(p.a)*2.7;p.y+=Math.sin(p.a)*2.7;p.x=Math.max(90,Math.min(480,p.x));p.y=Math.max(90,Math.min(480,p.y))}}else p.a=near?Math.atan2(p.y-near.y,p.x-near.x):0;
    S.up(1/60);if(m.hp<h)most=Math.max(most,h-m.hp);h=m.hp;low=Math.min(low,h);if(how==='bonk'&&m.hp<2)h=m.hp=3;shots=Math.max(shots,m.fly.length);if(b.has)steal=1;if(how!=='bonk'&&(m.hurts||steal))break}
  return{left:m.mon.length,most,hurt:m.hurts,shots,steal,secs:n/60|0,drop:m.gold+m.th.filter(o=>/nug|gem/.test(o.k)).length,hp:b.hp}}"""
WALK = """([lvl,up])=>{const S=__g.S.mine,V=__g.sv(),T=64;V.mine.lvl=V.mine.at=lvl;for(const k of['pick','boot','lamp','heart'])V.mine[k]=up;const c0=V.coins;__g.go('mine');const m=__g.m,keys=['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'],press=k=>{for(const q of keys)dispatchEvent(new KeyboardEvent(k.includes(q)?'keydown':'keyup',{key:q}))};let n=0;
  while(!m.win&&n++<60*300){if(n%8===1){const G=m.G,c=S.aim()||m.th.find(o=>o.k==='chest'),e=[c.x/T|0,c.y/T|0],from={},q=[e];from[e]=e;while(q.length){const [x,y]=q.shift();for(const [a,b] of[[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Y=y+b;if(from[[X,Y]]||!/[.o]/.test((G[Y]||[])[X]||'#'))continue;from[[X,Y]]=[x,y];q.push([X,Y])}}
      const h=[m.p.x/T|0,m.p.y/T|0],t=from[h]||h;let g=t+''===h+''?[c.x,c.y]:[(t[0]+.5)*T,(t[1]+.5)*T];const near=m.mon.find(b=>!b.out&&!b.un&&!b.zz&&Math.hypot(b.x-m.p.x,b.y-m.p.y)<95);if(near&&m.inv<=0)g=[near.x,near.y];
      const dx=g[0]-m.p.x,dy=g[1]-m.p.y,k=[];if(Math.abs(dx)>7)k.push(dx>0?'ArrowRight':'ArrowLeft');if(Math.abs(dy)>7)k.push(dy>0?'ArrowDown':'ArrowUp');press(k)}S.up(1/60)}
  press([]);return{win:!!m.win,secs:n/60|0,hurts:m.hurts,back:m.falls,stars:m.stars,lvl:V.mine.lvl,coins:V.coins-c0}}"""
FOES = 'zombie skeleton spider blob bat mole mummy ghost goblin golem chili snowie'.split(); BOSS = 'zombie spider blob mole snowie chili skeleton mummy golem goblin'.split()
a = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in ['walk'] if a[:1] == ['walk'] else a or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        old = {'lvl': 1, 'coins': 5, 'look': 'fluffy' if name == 'wide' else 'block', 'mine': {'lvl': 7, 'pick': 0, 'boot': 1, 'lamp': 0, 'got': [0, 1, 2, 3, 4, 5]}}
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps(old)))
        if name in ('flat', 'walk'): x.add_init_script(NO3D)
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; shot = lambda n: c.screenshot(path=str(SHOTS / f'mine-{n}-{name}.png'))
        if name == 'walk':
            lo, hi = int(a[1]), int(a[2])
            for l in range(lo, hi + 1): r = g(WALK, [l, min(6, (l - 1) // 7)]); ok(f'level {l} finished', r['win'] and r['lvl'] == l + 1 and r['coins'] >= 10 and 1 <= r['stars'] <= 3, r)
            ok('no page errors', not er, er[:1]); continue
        k = min(vw / 400, vh / 700); tap = lambda B: c.touchscreen.tap((B['x'] + B['w'] / 2) * k, (B['y'] + B['h'] / 2) * k)
        # an old save keeps its place, and the map lets him go back but not skip ahead
        g("__g.go('camp')"); c.wait_for_timeout(600); shot('camp'); ok(name + ': an old save keeps its level and golden trash', g("__g.sv().mine.lvl===7&&__g.sv().mine.got.length===6&&__g.sv().mine.boot===1"))
        g("__g.go('levels')"); c.wait_for_timeout(600); shot('levels'); T = [q for q in g("__g.B.map(({x,y,w,h})=>({x,y,w,h}))") if q['y'] > 60]; ok(name + ': only finished levels and the next one can be picked', len(T) == 7, len(T)); ok(name + ': those buttons are big enough', all(q['w'] >= 44 and q['h'] >= 30 for q in T), T[:1])
        tap(T[2]); c.wait_for_timeout(500); ok(name + ': picking level 3 gets it ready', g("__g.scene==='camp'&&__g.sv().mine.at===3")); g("__g.B.find(b=>b.main).fn()"); c.wait_for_timeout(300); ok(name + ': and Dig starts it', g("__g.scene==='mine'&&__g.m.n===3&&__g.m.job===2"))
        r = g("()=>{const m=__g.m,V=__g.sv();m.got=3;__g.S.mine.finish(m.th.find(o=>o.k==='chest'));return[V.mine.lvl,V.mine.at,V.mine.st[3],V.mine.got.length]}"); ok(name + ': playing an old level again gives stars but no new level', r == [7, 4, 3, 6], r); c.wait_for_timeout(2200); shot('stars')
        # a locked chest stays shut until the job is done
        r = g("()=>{const S=__g.S.mine,V=__g.sv(),out=[];for(const l of[2,3,4,5]){V.mine.at=l;V.mine.lvl=9;S.init();const m=__g.m,p=m.p,c=m.th.find(o=>o.k==='chest'),go=o=>{m.inv=9;p.x=o.x;p.y=o.y;for(let i=0;i<5;i++)S.up(1/60)};go(c);const shut=!m.win;for(const o of m.th.filter(o=>/key|star/.test(o.k)))go({x:o.x,y:o.y});if(l===4)m.mon=[];if(l===5)m.mon=m.mon.filter(b=>!b.boss);go(c);out.push(shut&&m.win>0)}return out}"); ok(name + ': the chest opens only when the job is done', all(r), r)
        r = g("()=>{const S=__g.S.mine,V=__g.sv();V.mine.at=4;S.init();const m=__g.m;m.idle=61;return S.open()}"); ok(name + ': it opens anyway if he cannot find the last ones', r)
        r = g(MAPS); ok(name + ': everything can be reached in every level', not r['bad'] and r['n'] == 1300, r); ok(name + ': all 12 bad guys turn up', sorted(r['kinds']) == sorted(FOES) and min(r['kinds'].values()) >= 5, r['kinds'])
        for f in FOES:
            r = g(SOLO, [f, 'bonk', 0]); ok(f'{name}: {f} can be bonked for gold', r.get('left') == 0 and r['drop'] >= 4 and r['most'] <= 1, r)
            r = g(SOLO, [f, 'back', 0]); ok(f'{name}: {f} can get you, one heart at a time', r.get('hurt') == 1 and r['most'] == 1, r)
        r = g(SOLO, ['goblin', 'gold', 0]); ok(name + ': the thief takes gold, not hearts', r['steal'] and not r['hurt'], r)
        for f in BOSS: r = g(SOLO, [f, 'bonk', 1]); ok(f'{name}: boss {f} can be beaten', r.get('left') == 0 and r['drop'] >= 15, r)
        for i, l in enumerate([5, 13, 25, 29, 36, 45, 50]):
            g("l=>{const V=__g.sv();V.mine.lvl=60;V.mine.at=l;__g.go('mine');const m=__g.m,b=m.mon.find(b=>b.boss)||m.mon[0];m.inv=0;m.hp=99;for(const [x,y] of[[0,100],[-80,70],[80,70],[90,0],[-90,0]])if(__g.S.mine.at(b.x+x,b.y+y)==='.'){m.p.x=b.x+x;m.p.y=b.y+y;break}}", l); c.wait_for_timeout(900); shot(f'level{l}')
        g("()=>{__g.sv().mine.lvl=51;__g.sv().mine.at=51;__g.go('levels')}"); c.wait_for_timeout(500); shot('all'); ok(name + ': all 50 levels show at the end', g("__g.B.filter(b=>b.y>60).length") == 50); g("__g.go('mine')"); c.wait_for_timeout(500); ok(name + ': and digging carries on after level 50', g("__g.scene==='mine'&&__g.m.n===51"))
        n = g("()=>new Promise(r=>{__g.sv().mine.at=47;__g.go('mine');let n=0,t=performance.now();const f=()=>{n++;performance.now()-t<2000?requestAnimationFrame(f):r(n/2)};f()})"); ok(name + ': a busy level runs smoothly', n > 40, n)
        g("__g.save&&__g.save();__g.go('camp')"); c.wait_for_timeout(300); c.reload(); c.wait_for_timeout(800); ok(name + ': stars and level are saved', g("__g.sv().mine.lvl===51&&__g.sv().mine.st[3]===3")); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL GOOD' if not bad else f'{len(bad)} FAILED: {bad}'); sys.exit(bool(bad))
