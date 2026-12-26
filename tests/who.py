"""Checks the Brooks / Dadda switch in both looks: python tests/who.py"""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
bad = []
def ok(n, c, x=''):
    print('ok  ' if c else 'FAIL', n, x); c or bad.append(n)
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'])
    for look in ['block', 'fluffy']:
        c = b.new_context(viewport={'width': 390, 'height': 760}).new_page(); er = []; c.on('pageerror', lambda e: er.append(str(e)))
        old = json.dumps({'lvl': 3, 'coins': 77, 'look': look, 'own': ['cape', 'cap'], 'wear': {'hat': 'cap', 'face': '', 'body': '', 'fur': 'blue'}})
        c.add_init_script("if(!sessionStorage.z){sessionStorage.z=1;localStorage.setItem('stinky-skunk',%s)}" % json.dumps(old))
        c.goto((Path(__file__).parent.parent / 'index.html').as_uri()); c.wait_for_timeout(1500)
        w = lambda: c.evaluate('__g.sv().wear')
        ok(look + ': an old save opens as Brooks with his clothes', w()['who'] == 'brooks' and w()['hat'] == 'cap' and w()['fur'] == 'blue')
        c.mouse.click(278, 27); c.wait_for_timeout(300)
        ok(look + ': Dadda on the title', w()['who'] == 'dadda' and w()['hat'] == '')
        c.evaluate("__g.sv().wear.body='cape'"); c.evaluate("__g.go('pet')"); c.wait_for_timeout(500); c.mouse.click(165, 27); c.wait_for_timeout(300)
        ok(look + ': Brooks on the pet screen, clothes kept', w()['who'] == 'brooks' and w()['hat'] == 'cap' and w()['body'] == '')
        c.mouse.click(278, 27); c.wait_for_timeout(300); c.evaluate("__g.go('title')"); c.reload(); c.wait_for_timeout(1200)
        ok(look + ': Dadda remembered after closing, clothes kept', w()['who'] == 'dadda' and w()['body'] == 'cape')
        ok(look + ': coins and level shared', c.evaluate('[__g.sv().coins,__g.sv().lvl]') == [77, 3])
        ok(look + ': no page errors', not er, er)
    b.close()
print('Failed:', bad or 'none'); sys.exit(bool(bad))
