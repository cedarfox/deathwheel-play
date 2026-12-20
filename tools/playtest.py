"""Real-browser command driver using an isolated profile; JSON-lines on stdin."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import argparse,json,sys,threading
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--browser',default=r'C:\Program Files\Google\Chrome\Application\chrome.exe')
parser.add_argument('--output',type=Path,default=root/'test-results')
parser.add_argument('--restore',type=Path)
args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root.parent/'mythlegend-readiness-tooling'))
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'web')))
threading.Thread(target=server.serve_forever,daemon=True).start()
errors=[];transcript=[]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=args.browser,headless=True)
    context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
    if args.restore:
        saved=json.loads(args.restore.read_text(encoding='utf-8'))
        context.add_init_script('localStorage.setItem("foxware.deathwheel.browser.v1.saves",'+json.dumps(json.dumps(saved))+')')
    page=context.new_page();page.set_default_timeout(15000)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(f'{r.status}: {r.url}') if r.status>=400 else None)
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    def state():
        return {'room':page.locator('#room').inner_text(),'story':page.locator('#story').inner_text(),'error':page.locator('#error').inner_text(),'status':page.locator('#status').inner_text(),'choices':page.locator('#choices').inner_text(),'errors':errors}
    def wait():
        page.wait_for_function("!document.querySelector('#command').disabled || document.querySelector('#error').textContent || document.querySelector('#status').textContent.includes('stopped')")
    def show():
        s=state();s['story']=s['story'][-1900:];print(json.dumps(s),flush=True)
    page.locator('#start').click();wait();show()
    try:
        for raw in sys.stdin:
            request=json.loads(raw)
            if request.get('quit'):break
            if request.get('reload'):
                page.reload();page.locator('#start').click();wait()
            elif 'screenshot' in request:
                page.screenshot(path=str(args.output/request['screenshot']),full_page=True)
            elif 'viewport' in request:
                page.set_viewport_size(request['viewport'])
            else:
                commands=request.get('commands',[request.get('command','')])
                for text in commands:
                    page.locator('#command').focus()
                    if text in ['Enter','Escape'] or page.locator('#choices button').count():
                        page.locator('#command').press(text)
                    else:
                        page.locator('#command').fill(text);page.locator('#command').press('Enter')
                    wait();transcript.append({'input':text,**state()})
            show()
    finally:
        (args.output/'transcript.json').write_text(json.dumps(transcript,indent=2),encoding='utf-8')
        (args.output/'errors.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
        (args.output/'slots.json').write_text(page.evaluate('localStorage.getItem("foxware.deathwheel.browser.v1.saves")') or '[]',encoding='utf-8')
        browser.close();server.shutdown()
