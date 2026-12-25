"""Checks the pet screen: poking, stroking, talking back, the need circles and old saves."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright as P
ROOT=Path(__file__).resolve().parent.parent
SHOTS=ROOT/'tests'/'shots';SHOTS.mkdir(exist_ok=True)
bad=[]
def ok(n,v):
    print('ok  ' if v else 'FAIL',n)
    if not v:bad.append(n)
with P() as p:
    # Chromium's pretend microphone beeps once a second
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);x=b.new_context(viewport={'width':390,'height':760});er=[]
    x.route('https://**',lambda r:r.abort())
    x.add_init_script("if(!localStorage.getItem('stinky-skunk'))localStorage.setItem('stinky-skunk',"+json.dumps(json.dumps({'lvl':3,'coins':44,'step':0,'own':['cap'],'wear':{'hat':'cap'},'mute':False}))+")")
    c=x.new_page();c.on('pageerror',lambda e:er.append(str(e)));c.goto((ROOT/'index.html').as_uri());c.wait_for_timeout(500)
    def s(n):c.screenshot(path=str(SHOTS/f'{n}.png'))
    g=c.evaluate
    ok('old save still works',g("[__g.sv().coins,__g.sv().lvl,__g.sv().wear.hat].join()")=='44,3,cap')
    g("__g.B.find(b=>b.main).fn()");c.wait_for_timeout(500);ok('Play opens the pet',g("__g.scene")=='pet')
    cx,cy=195,.44*760
    for n,px,py,want in [('head',cx,cy-60,'boop'),('belly',cx,cy+50,'giggle'),('feet',cx-30,cy+128,'giggle'),('tail',cx+110,cy-30,'oops')]:
        c.mouse.click(px,py);c.wait_for_timeout(120);ok(f'poke {n}',g("__g.m.r")==want);s('pet-'+n);c.wait_for_timeout(1700)
    for _ in range(5):c.mouse.click(cx+110,cy-30);c.wait_for_timeout(90)
    ok('five tail pokes: mega stink',g("__g.m.r")=='proud');c.wait_for_timeout(200);s('pet-mega');c.wait_for_timeout(2300)
    for _ in range(5):c.mouse.click(cx,cy-60);c.wait_for_timeout(90)
    ok('five head pokes: woozy',g("__g.m.r")=='dizzy');s('pet-dizzy');c.wait_for_timeout(2200)
    c.mouse.move(cx-50,cy-70);c.mouse.down()
    for i in range(8):c.mouse.move(cx+(50 if i%2 else -50),cy-70,steps=5)
    ok('stroking: happy',g("__g.m.r")=='love');s('pet-love');c.mouse.up();c.wait_for_timeout(300)
    # talk
    bx=lambda i:g(f"(()=>{{const b=__g.B.filter(b=>b.h===60)[{i}],k=innerWidth/400;return [(b.x+b.w/2)*k,(b.y+30)*k]}})()")
    c.mouse.click(*bx(1));c.wait_for_timeout(500);ok('microphone on',g("!!(__g.mic&&__g.mic.on)"));s('pet-listen')
    try:
        c.wait_for_function("!!__g.voice",timeout=4000)
    except Exception:c.mouse.click(*bx(1))   # beeps left no gap: press Stop, which must also repeat
    c.wait_for_timeout(100);ok('says it back',g("!!__g.voice"));ok('microphone off again',g("!__g.mic"));
    top=g("(async()=>{let m=0;while(__g.voice){m=Math.max(m,__g.mouth());await new Promise(requestAnimationFrame)}return m})()")
    ok(f'mouth moves with the sound ({top:.2f})',top>.15)
    c.wait_for_function("!__g.voice",timeout=15000)
    g("__g.listen()");c.wait_for_timeout(400);g("__g.go('closet')");ok('leaving turns the microphone off',g("!__g.mic"));g("__g.go('pet')")
    g("navigator.mediaDevices.getUserMedia=()=>Promise.reject(new Error('no'));__g.listen()");c.wait_for_timeout(300);ok('no microphone: no fuss',g("!__g.mic&&__g.scene==='pet'"));s('pet-nomic')
    # every need circle opens its rooms and comes back, without moving the level on
    for i,(k,rooms) in enumerate([('food',['eat']),('loo',['toilet','wash']),('clean',['bath','shower']),('nap',['bed']),('fun',['video'])]):
        g(f"__g.sv().need.{k}=.1");c.wait_for_timeout(150);
        if k=='clean':s('pet-dirty')
        q=g(f"(()=>{{const b=__g.B.filter(b=>b.h===110)[{i}],k=innerWidth/400;return [(b.x+b.w/2)*k,(b.y+40)*k]}})()");c.mouse.click(*q);seen=[]
        for r in rooms:
            c.wait_for_timeout(150);seen.append(g("__g.scene"))
            if r=='video':g("__g.m.v=0;__g.m.l=.1");c.wait_for_timeout(400)
            else:g("__g.S.end=.1");c.wait_for_function(f"__g.scene!=='{r}'",timeout=5000);c.wait_for_timeout(100)
        ok(f'{k} circle: {seen}',seen==rooms and g("__g.scene")=='pet' and g(f"__g.sv().need.{k}")>.9 and g("__g.sv().step===0&&__g.sv().lvl===3"))
    g("__g.sv().need.nap=.1");c.wait_for_timeout(200);s('pet-sleepy')
    # a week away must not empty the circles
    g("(()=>{const v=__g.sv();for(const k in v.need)v.need[k]=1;__g.go('pet');const d=JSON.parse(localStorage.getItem('stinky-skunk'));d.seen-=7*864e5;Storage.prototype.setItem=()=>{};localStorage['stinky-skunk']=JSON.stringify(d)})()")
    c.reload();c.wait_for_timeout(300);ok('a week away: low, not empty',g("Object.values(__g.sv().need).every(v=>v>=.29&&v<.35)"))
    ok('3D skunk in use',g('!!__g.S3'));g('__g.S3=null');g("__g.go('pet')");c.wait_for_timeout(400);s('pet-flat');ok('flat skunk still works without 3D',g("__g.scene==='pet'"))
    ok(f'no page errors {er or ""}',not er);b.close()
sys.exit(1 if bad else 0)
