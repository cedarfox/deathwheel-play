/* Browser adaptation for Bunyon 0.5. Copyright 2026 Foxware.
 * SPDX-License-Identifier: GPL-3.0-only */
import {WASI,WASIProcExit,File,OpenFile,PreopenDirectory,ConsoleStdout} from './vendor/wasi/index.js';
let instance,wasi,files,waiting=null,answer=null,stack,ended=false;
let windows=['',''];
const decoder=new TextDecoder('latin1'),encoder=new TextEncoder();
function memory(){return new Uint8Array(instance.exports.memory.buffer);}
function send(type,data={}){postMessage({type,...data});}
function input(kind,ptr,max){
  const exp=instance.exports;
  if(exp.asyncify_get_state()===2){
    exp.asyncify_stop_rewind();
    const text=answer;answer=null;
    if(kind===1)return text==='Escape'?0xfffffff8:text==='Enter'?0xfffffffa:text.charCodeAt(0)||13;
    const bytes=encoder.encode(text.replace(/[^\x20-\x7e]/g,'').slice(0,max-1));
    memory().set(bytes,ptr);memory()[ptr+bytes.length]=0;
    windows[0]+=text+'\n';return bytes.length;
  }
  waiting={kind};exp.asyncify_start_unwind(stack);return 0;
}
function saves(){return Array.from(files.entries()).filter(([name])=>/^DEATHWHEEL\.sav_[0-9]$/.test(name)).map(([name,file])=>({slot:Number(name.slice(-1)),bytes:Array.from(file.data)}));}
function run(){
  try{
    const status=wasi.start(instance);
    if(instance.exports.asyncify_get_state()===1){
      instance.exports.asyncify_stop_unwind();
      send('prompt',{windows,kind:waiting.kind,saves:saves(),saveSize:instance.exports.dw_save_size()});
    }else{ended=true;send('ended',{windows,saves:saves(),status});}
  }catch(error){
    if(error instanceof WASIProcExit){ended=true;send('ended',{windows,saves:saves(),status:error.code});}
    else send('error',{message:String(error),stack:error.stack});
  }
}
async function start(data){
  const [module,game]=await Promise.all([fetch('./bunyon.wasm?v=clock-1',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Interpreter download failed');return r.arrayBuffer();}),fetch('./game/DEATHWHEEL').then(r=>{if(!r.ok)throw Error('Game download failed');return r.arrayBuffer();})]);
  files=new Map([['DEATHWHEEL',new File(new Uint8Array(game))]]);
  wasi=new WASI(['bunyon','DEATHWHEEL'],[],[new OpenFile(new File([])),ConsoleStdout.lineBuffered(text=>send('diagnostic',{text})),ConsoleStdout.lineBuffered(text=>send('diagnostic',{text})),new PreopenDirectory('.',files)]);
  instance=(await WebAssembly.instantiate(module,{wasi_snapshot_preview1:wasi.wasiImport,env:{dw_input:input,dw_put:(win,ptr,len)=>{windows[win]+=decoder.decode(memory().subarray(ptr,ptr+len));windows[win]=windows[win].slice(-60000);},dw_clear:win=>windows[win]=''}})).instance;
  for(const {slot,bytes} of data.saves||[]){
    if(!Number.isInteger(slot)||slot<0||slot>9||!Array.isArray(bytes)||bytes.length!==instance.exports.dw_save_size()||!bytes.every(n=>Number.isInteger(n)&&n>=0&&n<=255))throw Error('A saved slot is invalid or from a different interpreter. Existing save storage has not been overwritten.');
    files.set('DEATHWHEEL.sav_'+slot,new File(Uint8Array.from(bytes)));
  }
  stack=instance.exports.dw_async_data();run();
}
onmessage=async({data})=>{
  try{
    if(data.type==='start')await start(data);
    if(data.type==='input'&&waiting&&!ended){answer=String(data.text);waiting=null;instance.exports.asyncify_start_rewind(stack);run();}
  }catch(error){send('error',{message:String(error),stack:error.stack});}
};
