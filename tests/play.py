"""Plays level 1 and every house game, and saves a picture of each screen."""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright as P
ROOT=Path(__file__).resolve().parent.parent
SHOTS=ROOT/'tests'/'shots';SHOTS.mkdir(exist_ok=True)
bad=[]
with P() as p:
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);c=b.new_page(viewport={'width':390,'height':760});er=[]
    c.on('pageerror',lambda e:er.append(str(e)));c.route('https://**',lambda r:r.abort())  # no network needed
    c.goto((ROOT/'index.html').as_uri());c.wait_for_timeout(700)
    def s(n):c.screenshot(path=str(SHOTS/f'{n}.png'))
    s('title')
    for n in ['pet','street','house','eat','bath','wash','toilet','shower','bed','video','win','closet']:
        c.evaluate("n=>{const s=__g.sv();s.step={eat:1,bath:2,wash:3,toilet:4,shower:5,bed:6,video:7}[n]||(n=='house'?4:0);if(n=='street')s.lvl=5;__g.go(n)}",n)
        c.wait_for_timeout(3600 if n=='street' else 1500)
        if n=='video': c.evaluate("__g.B.find(b=>b.main).fn()");c.wait_for_timeout(900)
        s(n)
    c.evaluate('__g.sv().wear.hat=__g.sv().wear.face=""')
    # playthrough
    c.evaluate("()=>{__g.sv().lvl=1;__g.sv().step=0;__g.go('street')}");c.wait_for_timeout(2600)
    c.mouse.move(200,400);c.mouse.down()
    for i in range(400):
        q=c.evaluate("()=>{if(__g.scene!='street')return null;const p=__g.q.p,a=[...__g.q.tr].sort((a,b)=>Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y))[0];return [a.x,a.y]}")
        if not q:break
        k=390/400;c.mouse.move(q[0]*k,(q[1]+30)*k);c.wait_for_timeout(120)
    c.mouse.up();print('after street',c.evaluate("[__g.scene,__g.sv().step]"),i)
    for st in range(1,8):
        c.wait_for_timeout(500);c.evaluate("__g.B.find(b=>b.main).fn()");c.wait_for_timeout(300);n=c.evaluate("__g.scene")
        for r in range(40):
            c.wait_for_timeout(150)
            if c.evaluate("__g.scene")!=n:break
            if n=='eat':
                for x in(100,200,300):
                    for y in(.71*760,.71*760+64):
                        if c.evaluate("__g.scene==='eat'&&!__g.S.end"):c.mouse.click(x*.975,y)
            elif n in('bath','wash','shower'):
                c.mouse.move(60,200);c.mouse.down()
                for y in range(170,480,18):
                    c.mouse.move(330 if (y//18)%2 else 60,y,steps=12)
                c.mouse.up()
            elif n=='toilet':c.mouse.click(195,340);c.wait_for_timeout(150)
            elif n=='bed':c.mouse.click(195,440);c.wait_for_timeout(200);c.mouse.click(335,310);c.wait_for_timeout(2300)
            elif n=='video':
                c.evaluate("(__g.B.find(b=>b.main)||{fn(){}}).fn()");c.wait_for_timeout(10500)
        if c.evaluate("__g.scene")==n:bad.append(n)
        print(n,'->',c.evaluate("[__g.scene,__g.sv().step,__g.sv().lvl]"),r)
    b.close()
print('Page errors:',er or 'none');print('Stuck scenes:',bad or 'none')
sys.exit(1 if er or bad else 0)
