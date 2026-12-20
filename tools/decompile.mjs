/* Private playthrough aid using Bunyon's built-in decompiler; GPL-3.0-only. */
import {WASI} from 'node:wasi';
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const temp=path.join(root,'build','decompile');fs.mkdirSync(temp,{recursive:true});
fs.copyFileSync(path.join(root,'web/game/DEATHWHEEL'),path.join(temp,'DEATHWHEEL'));
const wasi=new WASI({version:'preview1',args:['bunyon','--decompile'],preopens:{'.':temp},returnOnExit:true});
let instance,text='';
instance=(await WebAssembly.instantiate(fs.readFileSync(path.join(root,'web/bunyon.wasm')),{wasi_snapshot_preview1:wasi.wasiImport,env:{dw_input:()=>{throw Error('Unexpected prompt in decompiler')},dw_clear:()=>{},dw_put:(win,p,n)=>text+=Buffer.from(instance.exports.memory.buffer,p,n).toString('latin1')}})).instance;
wasi.start(instance);fs.writeFileSync(path.join(temp,'deathwheel.apl'),text);console.log('Decompiled for test planning:',text.length,'characters');
