"""Checks the three arcade games: python tests/arcade.py [tall|wide|flat], and python tests/arcade.py play maze 1 10 (or hop, or zoom)
The first checks the menu, touch, power-ups, the secret room and the picture speed. The second has a robot play those levels with the real
rules and says how each went. Each takes about a minute, so run a few side by side."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x if not v or 'level' in n else '', flush=True); v or bad.append(n)
NO3D = "HTMLCanvasElement.prototype.getContext=(o=>function(k,...a){return /webgl/.test(k)?null:o.call(this,k,...a)})(HTMLCanvasElement.prototype.getContext)"
KEYS = "const held={},press=(k,v)=>{if(!!held[k]===!!v)return;held[k]=v;dispatchEvent(new KeyboardEvent(v?'keydown':'keyup',{key:k}))},free=()=>{for(const k in held)press(k,0)};"
MAZE = "(lvl)=>{" + KEYS + """const S=__g.S.maze,V=__g.sv();V.arc={maze:{lvl,at:lvl,st:{}}};__g.go('maze');const m=__g.m,D=[[1,0],[0,1],[-1,0],[0,-1]],A=['ArrowRight','ArrowDown','ArrowLeft','ArrowUp'],open=new Set(['x']);let n=0,lost=0,h=m.hp,cell='',aim=-1;
  {const s=[[m.p.x,m.p.y]],see=new Set([m.p.y*m.c+m.p.x]);while(s.length){const [x,y]=s.pop();for(let d=0;d<4;d++)if(S.free(x,y,d)){const X=(x+D[d][0]+m.c)%m.c,Y=y+D[d][1],k=Y*m.c+X;if(!see.has(k)){see.add(k);s.push([X,Y])}}}for(const k of[...m.dots,...m.big])if(!see.has(k))return{win:false,why:'crumb out of reach'}}
  while(!m.win&&n++<60*400){const now=m.p.x+','+m.p.y;if(m.ready<=0&&(now!==cell||m.p.d<0)){cell=now;const near=new Set();for(const f of m.foes)if(!f.sc&&!(f.out>0))for(let a=-2;a<3;a++)for(let b=-2;b<3;b++)if(Math.abs(a)+Math.abs(b)<3)near.add((f.y+b)*m.c+f.x+a);
      const go=(avoid,want)=>{const q=[[m.p.x,m.p.y,-1]],see=new Set([m.p.y*m.c+m.p.x]);while(q.length){const [x,y,f]=q.shift(),k=y*m.c+x;if(f>=0&&(want>=0?k===want:m.dots.has(k)||m.big.has(k))){aim=k;return f}for(let d=0;d<4;d++)if(S.free(x,y,d)){const X=(x+D[d][0]+m.c)%m.c,Y=y+D[d][1],K=Y*m.c+X;if(see.has(K)||avoid&&near.has(K))continue;see.add(K);q.push([X,Y,f<0?d:f])}}return -1};let d=-1;if(aim>=0&&(m.dots.has(aim)||m.big.has(aim)))d=go(0,aim);if(d<0)d=go(0,-1);if(d>=0){const X=m.p.x+D[d][0],Y=m.p.y+D[d][1];if(near.has(Y*m.c+X)){const e=go(1,-1);if(e>=0)d=e}}for(let i=0;i<4;i++)press(A[i],i===d)}
    S.up(1/60);if(m.hp!==h){if(m.hp<h||m.hp===3&&h===1)lost++;h=m.hp}}free();return{win:!!m.win,secs:n/60|0,lost,back:m.falls,stars:m.stars,lvl:V.arc.maze.lvl}}"""
HOP = "(lvl)=>{" + KEYS + """const S=__g.S.hop,V=__g.sv(),U=44;V.arc={hop:{lvl,at:lvl,st:{}}};__g.go('hop');const m=__g.m,p=m.p;let n=0,hold=0,lost=0,h=3,far=0,still=0,wig=0;
  while(!m.win&&n++<60*240){const solid=(dx,dy)=>S.solid(p.x+dx,p.y+dy),boss=m.foes.find(f=>f.boss&&!f.out);let right=1,left=0,jump=0;
    if(p.x>far+4){far=p.x;still=0}else still++;
    const foe=m.foes.find(f=>!f.out&&!(f.pipe&&f.up<.05)&&f.x-p.x>0&&f.x-p.x<(f.k==='spider'?130:105)&&Math.abs(f.y-p.y)<70),wall=solid(46,-12)||solid(46,-34),gap=p.gr&&!p.on&&![1,2,3,4,5].some(k=>solid(26,k*U-20)),pl=m.plats.find(q=>q.b+q.w>p.x&&q.a<p.x+90);
    if(p.on){right=p.x<p.on.x+p.on.w-26||p.on.b-p.on.x<8}
    else if(gap&&pl){if(pl.x-pl.a>8){right=0;if(p.vx>20)left=1}else if(pl.y<11*U)jump=pl.x-p.x<20}else if(wall||gap||foe)jump=1;
    if(boss&&Math.abs(boss.x-p.x)<420){const d=boss.x-p.x;right=d>0;left=d<0;if(boss.inv>0&&Math.abs(d)<150){right=d<0;left=d>0}jump=Math.abs(d)<150&&p.gr}
    if(still>200){wig=60;still=0}if(wig>0){wig--;right=wig<30;left=wig>=30;jump=wig<26}
    if(jump&&p.gr&&!hold)hold=26;else if(hold)hold--;press('ArrowRight',right&&!left);press('ArrowLeft',left);press(' ',hold>2);S.up(1/60);if(m.hp<h)lost++;h=m.hp}
  free();return{win:!!m.win,secs:n/60|0,lost,back:m.falls,stars:m.stars,lvl:V.arc.hop.lvl,at:m.win?'':Math.round(p.x/U)+' of '+m.len}}"""
ZOOM = "(lvl)=>{" + KEYS + """const S=__g.S.zoom,V=__g.sv();V.arc={zoom:{lvl,at:lvl,st:{}}};__g.go('zoom');const m=__g.m,p=m.p;let n=0,hold=0,top=0,loops=0,was=0;
  while(!m.win&&n++<60*200){press('ArrowRight',1);const f=m.foes.find(f=>!f.out&&!f.h&&f.x-p.x>40&&f.x-p.x<60+Math.abs(p.v)*.3);if(f&&p.gr&&!m.fast&&!hold)hold=22;if(hold)hold--;press(' ',hold>2);S.up(1/60);top=Math.max(top,p.v);if(m.loop&&!was)loops++;was=!!m.loop;if(!isFinite(p.x+p.y+p.v))return{win:false,why:'lost his place'}}
  free();return{win:!!m.win,secs:n/60|0,par:m.par|0,top:top|0,hits:m.hits,loops,all:m.loops.length,got:m.got,of:m.total,stars:m.stars,lvl:V.arc.zoom.lvl}}"""
a = sys.argv[1:]
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name in ['play'] if a[:1] == ['play'] else a or ['tall', 'wide', 'flat']:
        er = []; vw, vh = (1100, 720) if name == 'wide' else (412, 860); x = b.new_context(viewport={'width': vw, 'height': vh}, has_touch=True)
        x.add_init_script("if(!localStorage['stinky-skunk'])localStorage['stinky-skunk']=%s" % json.dumps(json.dumps({'lvl': 1, 'coins': 5, 'look': 'fluffy' if name == 'wide' else 'block'})))
        if name in ('flat', 'play'): x.add_init_script(NO3D)
        c = x.new_page(); c.on('pageerror', lambda e: er.append(e.stack)); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1200); g = c.evaluate; shot = lambda n: c.screenshot(path=str(SHOTS / f'arcade-{n}-{name}.png'))
        if name == 'play':
            for l in range(int(a[2]), int(a[3]) + 1): r = g({'maze': MAZE, 'hop': HOP, 'zoom': ZOOM}[a[1]], l); ok(f'{a[1]} level {l}', r['win'] and r['lvl'] == l + 1 and r.get('loops', 0) >= r.get('all', 0) - 1, r)
            ok('no page errors', not er, er[:1]); continue
        k = min(vw / 400, vh / 700); W, H = vw / k, vh / k; cdp = x.new_cdp_session(c)
        def touch(kind, *pts): cdp.send('Input.dispatchTouchEvent', {'type': kind, 'touchPoints': [{'x': X * k, 'y': Y * k, 'id': i} for i, (X, Y) in enumerate(pts)]})
        g("__g.go('yard')"); c.wait_for_timeout(900); shot('yard'); c.touchscreen.tap(W / 2 * k, H * .8 * k); c.wait_for_timeout(500); ok(name + ': the Games machine in the yard opens the games', g('__g.scene') == 'arcade'); shot('menu')
        ok(name + ': only level 1 of each to start', g("__g.B.filter(b=>b.y>60).length") == 6 and g("['maze','hop','zoom'].every(k=>(__g.sv().arc?.[k]?.lvl||1)===1)")); g("__g.B.filter(b=>b.y>60)[0].fn()"); c.wait_for_timeout(300); ok(name + ': the first button opens the maze', g("__g.scene==='maze'&&__g.m.n===1"))
        c.wait_for_function("__g.m.ready<=0", timeout=9000); x0 = g("__g.m.p.x"); d = g("[0,2].find(d=>__g.S.maze.free(__g.m.p.x,__g.m.p.y,d))"); s = 1 if d == 0 else -1
        touch('touchStart', (W / 2, H / 2)); touch('touchMove', (W / 2 + s * 40, H / 2 + 3)); touch('touchEnd'); c.wait_for_timeout(450); ok(name + ': a swipe moves him', (g("__g.m.p.x") - x0) * s > 0); shot('maze')
        r = g("()=>{const m=__g.m,S=__g.S.maze,k=[...m.big][0];m.ready=0;m.p.x=k%m.c;m.p.y=k/m.c|0;m.p.d=-1;m.p.k=0;S.eat();const f=m.foes[0],s=m.sup>3&&f.sc;Object.assign(f,{x:m.p.x,y:m.p.y,d:-1,k:0,wait:0});m.p.want=-1;const c0=__g.sv().coins;S.up(1/60);return[s,f.out>0,__g.sv().coins-c0,m.hp]}"); ok(name + ': stinky trash lets him chase the bad guys', r[0] and r[1] and r[2] >= 2 and r[3] == 3, r)
        r = g("()=>{const m=__g.m,S=__g.S.maze,out=[];const n0=m.dots.size;for(let i=0;i<3;i++){m.sup=0;m.inv=0;m.ready=0;const f=m.foes[0];Object.assign(f,{x:m.p.x,y:m.p.y,d:-1,k:0,out:0,sc:0,wait:0});S.up(1/60);out.push(m.hp)}return[out,m.dots.size>=n0-2&&m.dots.size<=n0,m.falls]}"); ok(name + ': being caught never ends the game or puts crumbs back', r == [[2, 1, 3], True, 1], r)
        g("__g.go('hop')"); c.wait_for_timeout(700); x0 = g("__g.m.p.x"); touch('touchStart', (153, H - 74)); c.wait_for_timeout(350); touch('touchStart', (153, H - 74), (W - 70, H - 74)); c.wait_for_timeout(260); r = g("[__g.m.p.x,__g.m.p.gr,__g.m.p.y]"); shot('hop'); touch('touchEnd'); ok(name + ': two thumbs run and jump', r[0] > x0 + 40 and not r[1] and r[2] < 11 * 44 - 40, r)
        r = g("()=>{const S=__g.S.hop,m=__g.m,p=m.p,U=44,step=n=>{for(let i=0;i<n;i++)S.up(1/60)};m.foes=[];m.dive=null;p.x=(m.secret.x+1)*U;p.y=(11-m.secret.h)*U-2;p.vx=p.vy=0;step(110);const inn=m.inR,q=m.pipes.find(q=>q.back);p.x=(q.x+1)*U;p.y=(11-q.h)*U-2;p.vx=p.vy=0;step(160);return[inn,m.inR,Math.abs(p.x-(m.secret.x+1)*U)<5]}"); ok(name + ': the glowing pipe goes to the secret room and back', r == [1, 0, True], r)
        r = g("()=>{const S=__g.S.hop,out=[];for(const k of['burger','soda']){__g.go('hop');const m=__g.m,p=m.p;m.foes=[];m.drops.push({k,x:p.x,y:p.y-4,vx:0,vy:0,l:9,w:0});S.up(1/60);out.push(k==='burger'?m.big:m.spray);m.inv=0;S.hurt('x');out.push(m.hp,m.big+m.spray)}return out}"); ok(name + ': the burger and the spray work, and a bump only takes those', r == [1, 3, 0, 1, 3, 0], r)
        r = g("()=>{const S=__g.S.hop,out=[];for(let l=1;l<=36;l++){__g.sv().arc.hop={lvl:40,at:l,st:{}};S.init();const m=__g.m;for(const o of m.gold)if(S.solid(o.x,o.y))out.push(l+' gold in a wall');for(const f of m.foes)if(!f.pipe&&S.solid(f.x,f.y-20))out.push(l+' '+f.k+' in a wall');if(l%5===0&&m.foes.filter(f=>f.boss).length!==1)out.push(l+' boss')}return[...new Set(out)]}"); r2 = g("()=>{const S=__g.S.hop,out=[];for(let l=1;l<=36;l++){__g.sv().arc.hop={lvl:40,at:l,st:{}};S.init();const G=__g.m.G,n=__g.m.len;for(let x=1;x<n-1;x++)if(G[x][11]==='g'&&!G[x][10]){let a=x,b=x;while(a>0&&!G[a][10]&&G[a][11])a--;while(b<n&&!G[b][10]&&G[b][11])b++;const h=i=>{let k=0;while(k<11&&G[i]&&G[i][10-k])k++;return k};if(G[a][11]&&G[b]&&G[b][11]&&h(a)>3&&h(b)>3&&h(b)<11)out.push(l+' at '+x)}}return[...new Set(out)]}"); ok(name + ': no hole he cannot jump out of', not r2, r2[:6]); ok(name + ': nothing is stuck in a wall in 36 levels', not r, r[:6])
        g("__g.go('zoom')"); c.wait_for_timeout(500); touch('touchStart', (153, H - 74)); c.wait_for_timeout(1500); r = g("[__g.m.p.x,__g.m.p.v]"); shot('zoom'); touch('touchEnd'); ok(name + ': holding the arrow runs fast', r[0] > 250 and r[1] > 300, r)
        r = g("()=>{const S=__g.S.zoom,m=__g.m;m.got=20;m.inv=0;S.hurt('x','#fff');const a=[m.got,m.scat.length];for(let i=0;i<200;i++)S.up(1/60);return[...a,m.p.gr,m.win]}"); ok(name + ': a bump only drops some gold', r[:2] == [6, 14] and r[2] == 1 and not r[3], r)
        for s in ['hop', 'maze', 'zoom', 'arcade', 'hop', 'yard']: g(f"__g.go('{s}')"); c.wait_for_timeout(250)
        for s, l in [('maze', 9), ('hop', 13), ('zoom', 17)]:
            g(f"()=>{{const A=__g.sv().arc;A.{s}.lvl=30;A.{s}.at={l};__g.go('{s}')}}"); c.keyboard.down('ArrowRight'); c.wait_for_timeout(2500); n = g("()=>new Promise(r=>{let n=0,t=performance.now();const f=()=>{n++;performance.now()-t<2000?requestAnimationFrame(f):r(n/2)};f()})"); c.keyboard.up('ArrowRight'); shot(s + str(l)); ok(f'{name}: {s} runs smoothly', n > 40, n)
        g("()=>{__g.m.p.x=__g.m.goal-60;Object.assign(__g.m.p,{y:__g.S.zoom.gd(__g.m.goal-60),gr:1,pl:null,v:300});__g.m.loop=null}"); c.keyboard.down('ArrowRight'); c.wait_for_function("__g.B.some(b=>b.main)", timeout=9000); c.keyboard.up('ArrowRight'); c.wait_for_timeout(1500); shot('win'); g("__g.B.find(b=>b.main).fn()"); c.wait_for_timeout(300); ok(name + ': Next level goes on', g("__g.scene==='zoom'&&__g.m.n===18"))
        g("__g.go('arcade')"); c.wait_for_timeout(300); c.reload(); c.wait_for_timeout(800); ok(name + ': levels and stars are saved', g("__g.sv().arc.zoom.st[17]>=1&&__g.sv().arc.maze.lvl===30")); 
        g("()=>{const A=__g.sv().arc;A.maze={lvl:12,at:12,st:{1:3,2:2}};__g.go('arcade')}"); c.wait_for_timeout(300); g("__g.B.filter(b=>b.y>60)[1].fn()"); c.wait_for_timeout(600); shot('map'); r = g("[__g.scene,__g.B.filter(b=>b.y>60).length]"); ok(name + ': the map opens every level reached so far', r == ['arcmap', 12], r)
        g("__g.B.filter(b=>b.y>60)[3].fn()"); c.wait_for_timeout(300); ok(name + ': a level on the map starts it', g("__g.scene==='maze'&&__g.m.n===4"))
        r = g("()=>{const V=__g.sv(),A=V.arc,n0=V.own.length,win=n=>{A.maze.at=n;A.maze.lvl=Math.max(A.maze.lvl,n);__g.go('maze');const m=__g.m,k=[...m.dots][0];m.dots.clear();m.big.clear();m.ready=0;__g.S.maze.eat();__g.S.maze.up(1/60);return V.own.length-n0};const a=win(12);A.maze.lvl=15;const b=win(15);return[a,b,win(15),new Set(V.own).size===V.own.length]}"); c.wait_for_timeout(2600); shot('prize'); ok(name + ': the fifth level gives one prize, once', r == [0, 1, 1, True], r)
        for s, l in [('maze', 7), ('maze', 10), ('hop', 21), ('hop', 33), ('hop', 41), ('hop', 46), ('zoom', 6), ('zoom', 16), ('zoom', 36)]:
            g(f"()=>{{const A=__g.sv().arc;A.{s}.lvl=50;A.{s}.at={l};__g.go('{s}')}}"); c.keyboard.down('ArrowRight'); c.wait_for_timeout(3300); shot(s + str(l)); c.keyboard.up('ArrowRight')
        g("()=>{const A=__g.sv().arc;A.hop.lvl=51;__g.go('arcade')}"); c.wait_for_timeout(200); g("__g.B.filter(b=>b.y>60)[3].fn()"); c.wait_for_timeout(1200); shot('mapfull'); ok(name + ': no page errors', not er, er[:1]); x.close()
    b.close()
print('ALL GOOD' if not bad else f'{len(bad)} FAILED: {bad}'); sys.exit(bool(bad))
