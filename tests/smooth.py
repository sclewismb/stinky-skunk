"""Checks two things people notice at once: corners that jump, and parts of the skunk that flash. python tests/smooth.py"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(n, v, x=''):
    print('ok  ' if v else 'FAIL', n, x); v or bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); c = b.new_page(viewport={'width': 390, 'height': 760}, device_scale_factor=2); er = []; c.on('pageerror', lambda e: er.append(e.stack))
    c.goto((Path(__file__).resolve().parent.parent / 'index.html').as_uri()); c.wait_for_timeout(1000)
    # Drive a whole lap in tiny steps. The road ahead may slide sideways, but never by much more than in the step before
    j = c.evaluate("""()=>[0,1,2,3,4].map(k=>{__g.trk=k;let m=0;for(const z of[900,2000,4000]){let a=null,v=null;for(let cam=0;cam<19200;cam+=6){const f=__g.bends(cam)[1],x=(f(z)-f(420))*420/z;if(a!==null){const d=x-a;if(v!==null)m=Math.max(m,Math.abs(d-v));v=d}a=x}}return +m.toFixed(2)})""")
    ok('no corner jumps on any track', max(j) < 1, j)
    # The same on what is really drawn: where the road's left edge is on screen, 1200 ahead
    j = c.evaluate("""()=>[1,3].map(k=>{__g.trk=k;__g.go('race');const R=__g.S.race,r=__g.r,p=r.p;r.load=0;r.n=0;p.v=1000;let a=null,v=null,m=0,seen=0;for(let i=0;i<700;i++){p.d=2000+i*8;r.tip=0;R.draw();const b=__g.RG.b;let x=null;for(let o=0;o<b.length-44;o+=44){if(b[o+10]!==16)continue;const z1=b[o+2],z2=b[o+24];if(z1<=1200&&z2>1200){const f=(1/z1-1/1200)/(1/z1-1/z2);x=(b[o]+(b[o+33]-b[o])*f)*200;break}}if(x===null){a=v=null;continue}seen++;if(a!==null){const d=x-a;if(v!==null)m=Math.max(m,Math.abs(d-v));v=d}a=x}return[+m.toFixed(2),seen]})""")
    ok('no corner jumps in the finished picture', all(q[0] < 1 and q[1] > 500 for q in j), j)
    c.evaluate("__g.trk=0;__g.go('race')"); c.wait_for_function('__g.r.n<=0', timeout=20000); n = c.evaluate("__g.backsk.size")
    m = c.evaluate("(async()=>{const s=new Set(__g.backsk.keys()),a=performance.now();while(performance.now()-a<4000){__g.r.p.s=Math.sin((performance.now()-a)/300);__g.r.p.spin=0;await new Promise(requestAnimationFrame)}return[...__g.backsk.keys()].filter(k=>!s.has(k)).length})()")
    ok('turning uses pictures made before the start', m == 0, f'{n} ready, {m} made while driving')
    # Move him by a hair each time. A pixel that jumps and jumps straight back is a flash
    f = c.evaluate("""()=>{const S=__g.S3,n=300,out={},k=document.createElement('canvas');k.width=k.height=n;const g=k.getContext('2d',{willReadFrequently:true});
      for(const w of[{who:'brooks'},{who:'dadda'},...['cap','party','wizard','santa','banana','lid','crown'].map(hat=>({who:'brooks',hat})),...['nose','stache','shades','stars'].map(face=>({who:'dadda',face})),...['trash','tutu','jersey','cape'].map(body=>({who:'brooks',body}))])for(const yaw of w.hat||w.face||w.body?[-.5]:[-.5,.4,Math.PI,Math.PI-.3]){const F=[];
        for(let i=0;i<12;i++){S.shot({yaw,look:[i*.004,0]},{fur:'black',...w},1+i*.012,n);g.clearRect(0,0,n,n);g.drawImage(S.cv,0,0,n,n,0,0,n,n);F.push(g.getImageData(0,0,n,n).data)}
        let q=0;for(let j=0;j<n*n*4;j+=4){let f=0;for(let i=2;i<12;i++){const a=F[i-2][j]+F[i-2][j+1],b=F[i-1][j]+F[i-1][j+1],c=F[i][j]+F[i][j+1];if(Math.abs(b-a)>50&&Math.abs(b-c)>50&&Math.abs(a-c)<30)f++}if(f>=2)q++}
        out[[w.who,w.hat||w.face||w.body||'',yaw.toFixed(1)].join(' ')]=q}return out}""")
    ok('nothing on him flashes', max(f.values()) < 12, {k: v for k, v in f.items() if v > 3}); ok('no page errors', not er, er[:1]); b.close()
print('Failed:', bad or 'none'); sys.exit(bool(bad))
