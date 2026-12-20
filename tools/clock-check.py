"""Isolated clock diagnostics. Uses cloned test saves, never browser/user saves."""
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import argparse,json,sys,threading,struct,re
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--url');args=parser.parse_args()
sys.path.insert(0,str(root.parent/'mythlegend-readiness-tooling'))
from playwright.sync_api import sync_playwright
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'web')))
threading.Thread(target=server.serve_forever,daemon=True).start()
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
 page=browser.new_page();page.goto(args.url or f'http://127.0.0.1:{server.server_port}/')
 page.evaluate("""() => {
 window.boot=async saves=>{window.cw?.terminate();window.cw=new Worker('./engine-worker.js?v=clock-1',{type:'module'});window.ask=message=>new Promise((resolve,reject)=>{let timeout=setTimeout(()=>reject(Error("Worker response timed out: "+JSON.stringify(message))),10000);cw.onmessage=({data})=>{if(['error','prompt','ended'].includes(data.type))clearTimeout(timeout);if(data.type==='error')reject(Error(data.message));else if(['prompt','ended'].includes(data.type))resolve(data)};cw.postMessage(message)});await ask({type:'start',saves});await ask({type:'input',text:'Enter'});let reply=await ask({type:'input',text:saves.length?'Y':'N'});return saves.length?await ask({type:'input',text:'0'}):reply};
 window.input=text=>ask({type:'input',text});
 window.inspectClock=async()=>{let a=await input('#DUMP_TIMERS'),b=await input('#DUMP_FLAGS');return b.windows[0].slice(-6000)};
 }""")
 page.evaluate('boot([])');page.evaluate("input('SAVE GAME')")
 base=page.evaluate("input('0')")['saves'][0]
 assert len(base['bytes'])==1176,'Save layout changed'
 for name,room,hour,minute,night,commands in [
  ('sleep-morning',38,7,10,False,['SLEEP']),
  ('sleep-afternoon',38,15,10,False,['SLEEP']),
  ('sleep-to-midnight',38,16,10,False,['SLEEP']),
  ('sleep-exact-midnight',38,16,0,False,['SLEEP']),
  ('sleep-to-morning',38,23,10,True,['SLEEP']),
  ('sleep-wrong-room',17,15,10,False,['SLEEP']),
  ('bedroom-sunset',38,18,57,False,['WAIT']*5),
  ('outside-sunset',17,18,57,False,['WAIT']*5),
  ('bedroom-midnight',38,23,57,True,['WAIT']*5),
  ('outside-night',17,23,10,True,['WAIT']*3),
  ('bedroom-dawn',38,5,57,True,['WAIT']*5),
  *[(f'indoor-sunset-{room}',room,18,58,False,['WAIT']*2) for room in [37,31,41,28,27]],
  *[(f'night-hour-{h}',38,h,10,True,['WAIT']) for h in range(24)]]:
  print('CHECK:',name,flush=True)
  b=bytearray(base['bytes']);struct.pack_into('<i',b,0,room);struct.pack_into('<i',b,24+4*4,minute);struct.pack_into('<i',b,24+5*4,hour)
  flags=struct.unpack_from('<I',b,4)[0];flags=(flags|(1<<14)) if night else (flags&~(1<<14));struct.pack_into('<I',b,4,flags)
  b[152+28]=255 # Test-only pistol prevents unrelated shooting.
  b[152+44]=255 # Wet clothes: preserve the original sleep side effect.
  loaded=page.evaluate('s=>boot(s)',[{'slot':0,'bytes':list(b)}])
  assert loaded['type']=='prompt' and loaded['kind']==2,(name,loaded['windows'])
  def inspect(label):
   text=page.evaluate('inspectClock()');timers={int(k):int(v) for k,v in re.findall(r'timer (\d+)\s*=\s*(-?\d+)',text)};flag=re.findall(r'flag14=([01])',text)[-1]
   return {'after':label,'hour':timers[5],'minute':timers[4],'night':flag=='1','current':int(re.findall(r'current timer = (-?\d+)',text)[-1])}
  r={'name':name,'fixture':{'hour':hour,'minute':minute,'night':night},'samples':[inspect('restore')]}
  expected=(hour*60+minute+1)%(24*60) # Original restore runs one implicit turn.
  def verify(sample):
   assert (sample['hour'],sample['minute'])==divmod(expected,60),(name,sample,expected)
   assert sample['night']==(expected>=19*60 or expected<6*60),(name,sample)
   assert 0<=sample['current']<=7,('Shared route timer corrupted',name,sample)
  verify(r['samples'][0])
  for c in commands:
   page.evaluate('c=>input(c)',c);r['samples'].append(inspect(c))
   expected=(expected+1+(480 if c=='SLEEP' and room==38 else 0))%(24*60)
   verify(r['samples'][-1])
  if 'SLEEP' in commands:
   page.evaluate("input('SAVE GAME')");saved=page.evaluate("input('0')")['saves'][0]['bytes']
   assert saved[152+44]==(0 if room==38 else 255),'Sleep changed the wrong clothing state'
  results.append(r);print(json.dumps(r),flush=True)
 # A real night-dependent puzzle must respond to the corrected state.
 for h in [12,20]:
  b=bytearray(base['bytes']);struct.pack_into('<i',b,0,17)
  struct.pack_into('<i',b,44,h);b[152+28]=255
  page.evaluate('s=>boot(s)',[{'slot':0,'bytes':list(b)}])
  page.evaluate("input('EXAMINE PUMP')");page.evaluate("input('SAVE GAME')")
  saved=page.evaluate("input('0')")['saves'][0]['bytes']
  assert (saved[152+48]==17)==(h==20),'Pump night condition did not follow clock'
 browser.close()
server.shutdown();out=root/'test-results/clock-audit';out.mkdir(exist_ok=True);(out/'report.json').write_text(json.dumps(results,indent=2))
print(f'PASS: {len(results)} clock scenarios and day/night puzzle checks',flush=True)
