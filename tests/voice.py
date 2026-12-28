"""Checks the Voice button: python tests/voice.py"""
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT = Path(__file__).resolve().parent.parent; SHOTS = ROOT / 'tests' / 'shots'; SHOTS.mkdir(exist_ok=True); bad = []
def ok(n, v): print('ok  ' if v else 'FAIL', n); v or bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for name, w, h in [('tall', 412, 860), ('wide', 1100, 720)]:
        x = b.new_context(viewport={'width': w, 'height': h}, has_touch=True); er = []
        x.add_init_script("""window.said=[];window.beeps=0;speechSynthesis.speak=u=>{if(u.text.trim())said.push(u.text)};const f=AudioContext.prototype.createOscillator;AudioContext.prototype.createOscillator=function(){beeps++;return f.call(this)}""")
        c = x.new_page(); c.on('pageerror', lambda e: er.append(str(e))); c.goto((ROOT / 'index.html').as_uri()); c.wait_for_timeout(1500); g = c.evaluate; k = min(w / 400, h / 700)
        # the voice button is the small one lowest on the screen (the camera switch above it is the same size)
        def tap():
            q = g("(()=>{const l=__g.B.filter(b=>(b.w===92||b.w===118)&&b.h===44).sort((a,b)=>b.y-a.y)[0];return[l.x+46,l.y+22]})()"); c.touchscreen.tap(q[0] * k, q[1] * k); c.wait_for_timeout(300)
        n = lambda: g("said.length")
        c.screenshot(path=str(SHOTS / f'voice-title-{name}.png')); g("__g.go('hockey')"); c.wait_for_timeout(300); ok(name + ': the voice is on to start with', n() > 0 and not g("__g.sv().quiet"))
        g("__g.go('title')"); c.wait_for_timeout(300); tap(); ok(name + ': the title button turns it off', g("__g.sv().quiet"))
        a, z = n(), g("beeps"); g("__g.go('hockey')"); g("__g.S.hockey.start(1)"); g("__g.S.hockey.goal(0,__g.m.pk[0])"); c.wait_for_timeout(500)
        ok(name + ': no words', n() == a); ok(name + ': but still sound effects', g("beeps") > z)
        c.reload(); c.wait_for_timeout(1200); ok(name + ': it stays off next time', g("__g.sv().quiet")); g("__g.go('pet')"); c.wait_for_timeout(2500); ok(name + ': quiet on the pet screen', n() == 0); c.screenshot(path=str(SHOTS / f'voice-pet-{name}.png'))
        tap(); ok(name + ': the pet button turns it back on, and he says hi', not g("__g.sv().quiet") and n() == 1); ok(name + ': no page errors', not er); x.close()
    b.close()
print('Failed:', ', '.join(bad) or 'none'); sys.exit(bool(bad))
