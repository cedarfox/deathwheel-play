from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import threading,sys,json
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root.parent/'mythlegend-readiness-tooling'))
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root.parent)));threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/';out=root/'test-results/entry';out.mkdir(parents=True,exist_ok=True);checks=[]
def check(name,ok):
 assert ok,name
 checks.append(name);print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True);ctx=b.new_context();p=ctx.new_page();p.goto(base+'deathwheel-browser/web/')
 check('entry page does not load the game',p.locator('#monitor').count()==0 and p.locator('script[src*="app.js"]').count()==0)
 check('entry links to MythLegend selector',p.locator('a[href="https://cedarfox.github.io/mythlegend-play/"]').count()==1)
 check('data controls are under an initially closed section',not p.locator('.entry-data').evaluate('e=>e.open'))
 for w in [1440,1280,390,320]:
  p.set_viewport_size({'width':w,'height':900});check(f'entry fits {w}px',p.evaluate('document.documentElement.scrollWidth<=innerWidth'));p.screenshot(path=str(out/f'entry-{w}.png'),full_page=True)
 p.locator('#enterGame').click();check('game page has no data controls',p.locator('#clearOtherData,#deleteSaveData').count()==0)
 check('entry-page link remains accessible',p.get_by_role('link',name='Entry page',exact=True).get_attribute('href')=='index.html')
 p.goto(base+'mythlegend-play/');check('MythLegend links to Death Wheel entry',p.locator('a[href="https://cedarfox.github.io/deathwheel-play/"]').count()==1)
 b.close()
server.shutdown();(out/'checks.json').write_text(json.dumps(checks,indent=2));print('TOTAL',len(checks))
