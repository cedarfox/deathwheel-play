"""Repeatable real-browser preservation checks. Isolated profiles only."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import argparse,json,sys,threading
from urllib.parse import urljoin
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--browser',required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--url')
args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(root.parent/'mythlegend-readiness-tooling'))
from playwright.sync_api import sync_playwright
report={'checks':[],'errors':[],'browser':args.browser}
def check(name,result):
    assert result,name
    report['checks'].append(name);print('PASS:',name,flush=True)
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*unused):pass
server=None
if not args.url:
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    args.url=f'http://127.0.0.1:{server.server_port}/web/game.html'
if args.url.endswith('/'):args.url+='game.html'
STORE='foxware.deathwheel.browser.v1.saves'
try:
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=args.browser,headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True)
        page=context.new_page();page.set_default_timeout(15000)
        page.on('pageerror',lambda e:report['errors'].append(str(e)))
        page.on('response',lambda r:report['errors'].append(f'{r.status}: {r.url}') if r.status>=400 else None)
        def wait():
            page.wait_for_function("!document.querySelector('#command').disabled || document.querySelector('#error').textContent || document.querySelector('#status').textContent.includes('stopped')")
            assert not page.locator('#error').inner_text(),page.locator('#error').inner_text()
        def command(text):
            if page.locator('#choices button').count():page.locator('#command').press(text)
            else:page.locator('#command').fill(text);page.locator('#command').press('Enter')
            wait()
        def controls():
            if 'game-only' in (page.locator('body').get_attribute('class') or '') and page.locator('#gameMenu').get_attribute('aria-expanded')!='true':page.locator('#gameMenu').click()
        page.goto(args.url)
        check('welcome page has a prominent instructions link',page.locator('header .instructions-link').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)>=22"))
        page.locator('#start').click();wait()
        check('default starts playable inside the page',page.locator('header').is_visible() and page.locator('#playView').input_value()=='page')
        page.locator('#playView').select_option('game')
        check('original title and 1985 Foxware credit run in WebAssembly','Adventure #3 by Foxware @1985' in page.locator('#story').inner_text())
        check('How to play is a readable boxed control',page.locator('#gameBar a').evaluate("e=>e.classList.contains('file-button') && parseFloat(getComputedStyle(e).fontSize)>=18 && e.getBoundingClientRect().height>=42"))
        check('Start switches to game-only browser view',page.locator('header').is_hidden() and page.locator('#credits').is_hidden() and page.locator('#gameControls').is_hidden())
        for width,height in [(1440,1000),(1280,720),(390,844)]:
            page.set_viewport_size({'width':width,'height':height})
            page.wait_for_function("()=>{const p=document.querySelector('#story'),s=p.firstElementChild;return document.querySelector('#screen').dataset.title==='true' && s && parseFloat(s.style.fontSize)>0 && p.scrollHeight<=p.clientHeight+1 && p.scrollWidth<=p.clientWidth+1}")
            check(f'original title fits without wrapping or scrolling at {width}x{height}',page.locator('#story span').evaluate("e=>getComputedStyle(e).whiteSpace==='pre'"))
            check(f'game fills viewport without page scrolling at {width}x{height}',page.evaluate('document.documentElement.scrollHeight<=innerHeight+1 && document.querySelector("#monitor").getBoundingClientRect().bottom<=innerHeight+1'))
            page.screenshot(path=str(args.output/f'title-{width}.png'),full_page=True)
        page.set_viewport_size({'width':1440,'height':1000})
        before_url=page.url
        with context.expect_page() as opened:page.locator('#gameBar a[href^="instructions.html"]').click()
        guide=opened.value;guide.wait_for_load_state()
        check('How to play opens separately and leaves title intact',guide.locator('#instructions').count()==1 and page.url==before_url and page.locator('#screen').get_attribute('data-title')=='true')
        check('instructions use larger readable text',guide.locator('#instructions').evaluate("e=>parseFloat(getComputedStyle(e).fontSize)>=22"))
        guide_text=guide.locator('#instructions').inner_text()
        check('guide keeps sleep and flashlight warnings','SLEEP advances the clock by eight hours' in guide_text and '50 turns of light' in guide_text)
        check('guide lists commands without puzzle solutions','commands to try' in guide_text and 'black box' not in guide_text and 'small office' not in guide_text and 'catwalk' not in guide_text)
        check('instructions link requests a fresh copy','refresh=' in guide.url)
        guide.screenshot(path=str(args.output/'instructions.png'),full_page=True)
        guide.close()
        controls()
        with context.expect_page() as menu_opened:page.locator('#gameControls a[href^="instructions.html"]').click()
        menu_guide=menu_opened.value;menu_guide.wait_for_load_state()
        check('game menu instructions open separately',menu_guide.locator('#instructions').count()==1 and page.url==before_url)
        menu_guide.close();page.locator('#gameMenu').click()
        command('Enter');command('N')
        check('original opening shuttle, west exit and watch','space shuttle' in page.locator('#room').inner_text().lower() and 'Digital watch' in page.locator('#room').inner_text())
        check('desktop starts with larger 32-pixel text',page.locator('#screen').evaluate("e=>getComputedStyle(e).fontSize==='32px'"))
        check('room and story have a clear separator and gap',page.locator('#room').evaluate("e=>parseFloat(getComputedStyle(e).borderBottomWidth)>=12 && parseFloat(getComputedStyle(e).marginBottom)>=8"))
        controls();page.locator('#textSize').focus();page.locator('#textSize').press('Home');page.locator('#textSize').press('ArrowRight')
        check('game menu adjusts text size',page.locator('#screen').evaluate("e=>getComputedStyle(e).fontSize==='15px'"))
        page.locator('#roomSize').focus();page.locator('#roomSize').press('End')
        check('game menu adjusts room/story split',page.locator('#room').evaluate("e=>getComputedStyle(e).flexBasis==='60%'"))
        page.locator('#resetDisplay').click();check('reset display restores automatic sizes',page.locator('#screen').evaluate("e=>!e.style.getPropertyValue('--play-text-size')&&!e.style.getPropertyValue('--room-share')"))
        page.locator('#gameMenu').click()
        command('READ WATCH')
        watch_text=page.locator('#story').inner_text()
        check('watch displays zero-padded 24-hour time','The time is ... 13:01' in watch_text)
        check('watch time occupies its own line',next(line for line in watch_text.splitlines() if line.startswith('The time is'))=='The time is ... 13:01')
        command('EXAMINE WATCH');command('W');command('EXAMINE LOCKER')
        transcript=page.locator('#story').inner_text()
        check('TI history puts newest completed command first',transcript.index('EXAMINE LOCKER')<transcript.index('What shall I do? W')<transcript.index('EXAMINE WATCH'))
        check('current prompt sits between room and older text',page.locator('#prompt').inner_text()=='What shall I do?' and page.evaluate("document.querySelector('#room').getBoundingClientRect().bottom<=document.querySelector('#commandForm').getBoundingClientRect().top && document.querySelector('#commandForm').getBoundingClientRect().bottom<=document.querySelector('#story').getBoundingClientRect().top"))
        check('TI gameplay clears startup restore instructions','restore a previously saved game' not in transcript)
        page.screenshot(path=str(args.output/'ti-turn-order.png'),full_page=True)
        command('E');command('TAKE BRIEFCASE');command('OPEN BRIEFCASE');command('W');command('W');command('GO DESK');command('CLOSE BRIEFCASE');command('TAKE BADGE')
        check('item actions, travel and security badge work','Security badge' in page.locator('#room').inner_text())
        command('SAVE GAME');command('0')
        before=page.locator('#room').inner_text()
        saved=json.loads(page.evaluate(f'localStorage.getItem({json.dumps(STORE)})'))
        check('SAVE GAME writes slot zero',len(saved)==1 and saved[0]['slot']==0 and len(saved[0]['bytes'])>1000)
        command('N');page.reload();page.locator('#start').click();wait();command('Enter');command('Y');command('0')
        check('reload and restore recover room and inventory',page.locator('#room').inner_text()==before)
        command('SAVE GAME');command('Escape')
        check('Escape cancels save without modifying slot',json.loads(page.evaluate(f'localStorage.getItem({json.dumps(STORE)})'))==saved and 'Save Aborted' in page.locator('#story').inner_text())
        controls()
        with page.expect_download() as event:page.locator('#export').click()
        backup=args.output/'saved-slots.json';event.value.save_as(str(backup))
        check('downloaded backup includes original game identity',json.loads(backup.read_text())['slots']==saved)
        page.on('dialog',lambda dialog:dialog.accept())
        page.locator('#import').set_input_files(str(backup));wait()
        page.locator('#choices').get_by_role('button',name='Enter',exact=True).wait_for()
        command('Enter');command('Y');command('0')
        check('import restarts safely and restored slot remains playable',page.locator('#room').inner_text()==before)
        bad=args.output/'invalid-save.json';bad.write_text('{"format":"wrong"}')
        controls()
        page.locator('#import').set_input_files(str(bad))
        page.locator('#error').filter(has_text='Not a Death Wheel').wait_for()
        check('invalid import leaves existing save data unchanged',json.loads(page.evaluate(f'localStorage.getItem({json.dumps(STORE)})'))==saved)
        page.reload();page.locator('#start').click();wait();command('Enter');command('Y');command('0')
        check('TI pixel font loads locally',page.evaluate("async()=>{await document.fonts.load('24px TI99');return document.fonts.check('24px TI99')}") is True)
        check('screen keeps original green and black',page.locator('#screen').evaluate("e=>getComputedStyle(e).backgroundColor==='rgb(115, 200, 115)' && getComputedStyle(e).color==='rgb(0, 0, 0)'"))
        for width,height in [(1440,1000),(1280,720),(390,844)]:
            page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(80)
            check(f'no horizontal clipping at {width}x{height}',page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'))
            check(f'latest story text stays visible after resizing to {width}',page.locator('#story').evaluate('e=>e.scrollTop<=1'))
            page.screenshot(path=str(args.output/f'game-{width}.png'),full_page=True)
        page.locator('#playView').select_option('game')
        page.locator('#showPage').click()
        check('page and credits remain accessible without ending game','Harry James Fox' in page.locator('#credits').inner_text() and '1985 Foxware' in page.locator('#credits').inner_text() and not page.locator('#command').is_disabled())
        page.locator('#returnToGame').click()
        check('return to game restores game-only layout',page.locator('#credits').is_hidden() and not page.locator('#command').is_disabled())
        check('historical review link identifies PDF page 6',page.locator('a[href*="MAR-APR.pdf#page=6"]').count()==1)
        for url in ['bunyon.wasm','game/DEATHWHEEL','source.zip','vendor/BUNYON-GPL-3.0.txt','vendor/ti-font/ti99.ttf','GAME-LICENSE.txt','THIRD-PARTY-NOTICES.txt']:
            response=context.request.get(urljoin(args.url,url));check('published asset: '+url,response.ok)
        fullscreen_page=context.new_page();fullscreen_page.goto(args.url)
        fullscreen_page.locator('#fullscreen').click()
        fullscreen_page.wait_for_function("document.fullscreenElement && document.querySelector('#screen').dataset.title==='true'")
        check('Full screen before Start launches the playable title',fullscreen_page.locator('#choices button').is_visible())
        fullscreen_page.locator('#choices button').click()
        fullscreen_page.wait_for_function("document.querySelector('#choices').textContent.includes('N')")
        fullscreen_page.locator('#choices').get_by_role('button',name='N',exact=True).click()
        fullscreen_page.wait_for_function("document.querySelector('#room').textContent.includes('space shuttle')")
        check('new adventure works when launched from Full screen',not fullscreen_page.locator('#command').is_disabled())
        fullscreen_page.evaluate('document.exitFullscreen()');fullscreen_page.close()
        check('no browser errors or missing assets',not report['errors'])
        browser.close()
except Exception as error:
    report['failure']=str(error);print('FAIL:',error,flush=True)
finally:
    (args.output/'report.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    if server:server.shutdown()
if 'failure' in report:raise SystemExit(1)
