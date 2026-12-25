"""Checks the installable copy: opens offline, keeps progress, repairs itself, and picks up new versions."""
import functools,http.server,json,shutil,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright as P
ROOT=Path(__file__).resolve().parent.parent
bad=[]
def ok(n,v):
    print('ok  ' if v else 'FAIL',n)
    if not v:bad.append(n)
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webmanifest':'application/manifest+json','.js':'text/javascript'}
    def log_message(self,*a):pass
def serve(d,port=0):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',port),functools.partial(H,directory=str(d)));threading.Thread(target=s.serve_forever,daemon=True).start();return s
def stop(s):s.shutdown();s.server_close()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp,P() as p:
    d=Path(tmp)/'game';shutil.copytree(ROOT,d,ignore=shutil.ignore_patterns('.git','tests'))
    srv=serve(d);port=srv.server_address[1];url=f'http://127.0.0.1:{port}/'
    b=p.chromium.launch(args=['--use-angle=d3d11','--enable-gpu','--ignore-gpu-blocklist']);cx=b.new_context(viewport={'width':390,'height':760},has_touch=True);c=cx.new_page();er=[];out=[]
    c.on('pageerror',lambda e:er.append(str(e)));c.on('request',lambda r:out.append(r.url) if not r.url.startswith((url,'data:','blob:')) else None)
    c.goto(url);c.evaluate("navigator.serviceWorker.ready.then(()=>1)");c.wait_for_function("navigator.serviceWorker.controller")
    man=json.loads((ROOT/'manifest.webmanifest').read_text());ok('manifest icons exist',all((ROOT/i['src']).exists() for i in man['icons']))
    cdp=cx.new_cdp_session(c);e=cdp.send('Page.getInstallabilityErrors')['installabilityErrors'];e=[x for x in e if x['errorId']!='in-incognito'];ok(f'browser says installable {e or ""}',not e)
    c.goto(url+'manifest.webmanifest')  # same address, but no running game to save over this
    c.evaluate("localStorage.setItem('stinky-skunk',JSON.stringify({lvl:4,coins:77,step:0,own:[],wear:{},mute:true}))")
    # another family app on the same address clears the saved copy; one online visit repairs it
    c.evaluate("caches.keys().then(k=>Promise.all(k.map(x=>caches.delete(x))))");c.goto(url);c.wait_for_timeout(800)
    stop(srv);c.close();c=cx.new_page();c.on('pageerror',lambda e:er.append(str(e)));c.goto(url);c.wait_for_timeout(800)
    ok('opens with no internet','Stinky Skunk' in c.title())
    ok('font works offline',c.evaluate("[...document.fonts].some(f=>f.status==='loaded')"))
    ok('progress kept',c.evaluate("JSON.parse(localStorage.getItem('stinky-skunk')).coins")==77)
    # publish a new version while the game sits open on the title screen
    srv=serve(d,port);i=d/'index.html';i.write_text(i.read_text(encoding='utf-8').replace('<title>','<title>NEW '),encoding='utf-8')
    w=d/'sw.js';w.write_text(w.read_text(encoding='utf-8').replace("const CACHE = 'stinky-skunk-v","const CACHE = 'stinky-skunk-v9"),encoding='utf-8')
    c.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    try:c.wait_for_function("document.title.startsWith('NEW')",timeout=8000);n=1
    except Exception:n=0
    ok('open game picks up a new version',n);ok('progress kept after update',c.evaluate("JSON.parse(localStorage.getItem('stinky-skunk')).coins")==77)
    ok(f'no page errors {er or ""}',not er);ok(f'nothing loaded from other sites {out or ""}',not out)
    b.close();stop(srv)
sys.exit(1 if bad else 0)
