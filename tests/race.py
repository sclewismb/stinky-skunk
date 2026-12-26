"""Stinky Kart: practice races at high speed on every track, then real touches, the pick-ups and the prize."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright as P
ROOT=Path(__file__).resolve().parent.parent;SHOTS=ROOT/'tests'/'shots';SHOTS.mkdir(exist_ok=True)
bad=[];er=[]
def ok(v,n,x=''):
    print('ok  ' if v else 'FAIL',n,x)
    if not v:bad.append(n)
SIM="""([k,how])=>{__g.trk=k;__g.go('race');const R=__g.S.race,r=__g.r,key=v=>{for(const [n,w] of[['ArrowLeft',-1],['ArrowRight',1]])dispatchEvent(new KeyboardEvent(v===w?'keydown':'keyup',{key:n}))};
 r.load=0;r.n=.01;let n=0,seen=0,led=0,w=0,spins=0,was=0;const L=19200;
 while(!r.end&&n<60*150){n++;const p=r.p;
  if(how==='good'&&n%6===0){let tx=0,b=1e9;for(const i of r.it){const z=((i.z-p.d)%L+L)%L;if(!(i.off>0)&&z>60&&z<900&&i.k!=='peel'&&z<b){b=z;tx=i.x}}for(const i of r.it){const z=((i.z-p.d)%L+L)%L;if(i.k==='peel'&&z<600&&Math.abs(i.x-tx)<80)tx=i.x+(i.x>0?-110:110)}w=tx-p.x>25?1:tx-p.x<-25?-1:0;key(w)}
  if(how==='wild'&&n%30===0)key(w=[-1,0,1][Math.random()*3|0]);
  if(how!=='none'&&r.gear&&n%90===0)R.use();R.up(1/60);if(r.riv.some(a=>Math.abs(a.d-p.d)<900))seen++;if(r.pl===1)led++;if(p.spin>0&&!was)spins++;was=p.spin>0}
 key(9);return{pl:r.pl,sec:Math.round(n/60),near:Math.round(seen/n*100),led:Math.round(led/n*100),spins,end:!!r.end}}"""
with P() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);x=b.new_context(viewport={'width':390,'height':760},has_touch=True);c=x.new_page()
    c.on('pageerror',lambda e:er.append(e.stack));c.goto((ROOT/'index.html').as_uri());c.wait_for_timeout(1200)
    for how in['good','wild','none']:
        a=[c.evaluate(SIM,[k,how]) for k in range(5) for _ in range(4)];pl=[q['pl'] for q in a];m=lambda k:round(sum(q[k] for q in a)/len(a))
        ok(all(q['end'] for q in a),how+' driver always finishes',f"places {pl}, {m('sec')} s, a rival close by {m('near')}%, in front {m('led')}%, spins {m('spins')}")
        if how=='good':ok(sum(pl)/20<2.6,'good driving is rewarded')
    # a real race with fingers
    c.evaluate("__g.trk=0;__g.sv().coins=0;__g.go('race')");c.wait_for_function('__g.r.n<=0',timeout=20000);c.wait_for_timeout(700)
    x0=c.evaluate('__g.r.p.x');t=x.new_cdp_session(c);t.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':330,'y':500}]});c.wait_for_timeout(500)
    c.screenshot(path=str(SHOTS/'race.png'));t.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});c.wait_for_timeout(60);x1=c.evaluate('__g.r.p.x');ok(x1>x0+40,'holding the right side steers right',f'{x0:.0f} to {x1:.0f}')
    c.evaluate("__g.r.it=__g.r.it.filter(i=>i.k!=='can')") # or a can refills the button straight after it is used
    for k,test in[('soda','p.boost>1.5'),('lid','p.sh>7'),('banana','it.some(i=>i.mine)'),('chili','riv.some(a=>a.spin>0)'),('rocket','(__g.r.rk.length===1||riv.some(a=>a.spin>0))')]:
        c.evaluate("k=>{__g.r.gear=k;__g.r.riv.forEach(a=>a.spin=0)}",k);c.wait_for_timeout(120);c.touchscreen.tap(195,690);c.wait_for_timeout(120);ok(c.evaluate(f'(()=>{{const {{p,it,riv,gear}}=__g.r;return !gear&&{test}}})()'),k+' button works',c.evaluate('[__g.r.it.filter(i=>i.mine).length,__g.r.riv.filter(a=>a.spin>0).length]'))
    hit=c.evaluate("""()=>{const R=__g.S.race,r=__g.r,p=r.p;r.it.length=r.rk.length=0;p.d=9000;p.spin=0;r.riv.forEach((a,i)=>{a.d=9600+i*700;a.spin=0});r.gear='rocket';R.use();let h=[0,0,0,0,0];for(let i=0;i<150;i++){R.up(1/60);h=h.map((v,i)=>v||(r.riv[i].spin>0?1:0))}
      const one=h.join('');p.d=30000;r.riv.forEach(a=>{a.d=20000;a.spin=0});r.gear='rocket';R.use();for(let i=0;i<150;i++)R.up(1/60);return[one,r.rk.length,p.spin>0]}""")
    ok(hit==['10000',0,False],'rocket spins only the racer just in front, and is harmless in first place',hit)
    q=c.evaluate("""()=>{const R=__g.S.race,r=__g.r,p=r.p,out={};const calm=()=>{r.it.length=r.rk.length=0;r.gear='';p.spin=p.boost=p.sh=0;p.sl=-1e9;p.dr=0;p.ds=0;p.x=0;p.s=0;r.riv.forEach(a=>a.d=100);p.v=1000};
      calm();p.d=30*120-200;let top=0,air=0;for(let i=0;i<120;i++){R.up(1/60);top=Math.max(top,p.h||0);if(p.air)air++}out.jump=top>110&&air>40&&air<75&&p.h===0;
      const h=R.held;const drift=n=>{calm();p.d=20*120*7+300;R.held=()=>p.x>150?-1:1;let b=0;R.held=()=>1;for(let i=0;i<n;i++){p.x=0;R.up(1/60)}const d=p.dr;R.held=()=>0;R.up(1/60);return[d,p.boost]};
      const a=drift(20),b=drift(50),c=drift(90);R.held=h;out.drift=a[1]===0&&b[1]>.5&&b[1]<.8&&c[1]>1;
      calm();p.sl=0;p.d=52*120;r.riv[0].d=p.d+300;for(let i=0;i<80&&!p.boost;i++){r.riv[0].x=p.x=0;r.riv[0].d=p.d+300;r.riv[0].spin=0;R.up(1/60)}out.slip=p.boost>.5;p.sl=0;return out}""")
    for k,v in q.items():ok(v,{'jump':'ramps: up, over and down again','drift':'drift: nothing, small boost, big boost','slip':'slipstream gives a boost'}[k])
    s=c.evaluate("""()=>[.6,2.5].map(at=>{__g.go('race');const R=__g.S.race,r=__g.r,h=R.held;r.load=0;R.held=()=>r.n<at?1:0;for(let i=0;i<400&&r.n>0;i++)R.up(1/60);R.held=h;return r.p.boost>1})""")
    ok(s==[True,False],'touching on 1 gives a super start, too early does not',s)
    c.wait_for_timeout(300);c.evaluate("__g.r.load=0;__g.r.n=0")
    n=c.evaluate("()=>{const r=__g.r;r.p.d=19200*3-100;const s=__g.sv();return s.coins}");c.wait_for_timeout(1600);q=c.evaluate('[__g.r.end>0,__g.sv().coins,__g.r.win,__g.sv().kart[0],JSON.parse(localStorage.getItem("stinky-skunk")).kart[0]]')
    ok(q[0] and q[1]>=n+q[2] and q[3]==q[4]>0,'finishing pays coins and saves the best place',q);c.screenshot(path=str(SHOTS/'race-end.png'))
    c.touchscreen.tap(195,720);c.wait_for_timeout(300);ok(c.evaluate("__g.r.end===0&&__g.scene==='race'"),'Next track starts another race')
    ok(not er,'no page errors',er);b.close()
print('Failed:',bad or 'none');sys.exit(1 if bad or er else 0)
