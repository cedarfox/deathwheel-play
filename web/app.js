/* Foxware browser frontend, December 2026. SPDX-License-Identifier: GPL-3.0-only */
const $=id=>document.getElementById(id),STORE='foxware.deathwheel.browser.v1.saves';
let worker,kind=0,running=false,saveSize=0,slots=[],history=[],historyIndex=0;
let titleText='';
function fitTitle(){
  if(!titleText)return;
  const story=$('story'),span=story.firstElementChild;if(!span)return;
  const lines=titleText.split('\n'),cols=Math.max(...lines.map(line=>line.length));
  const probe=document.createElement('canvas').getContext('2d');probe.font='100px TI99';
  const advance=probe.measureText('M').width/100;
  const width=story.clientWidth-16,height=story.clientHeight-16;
  const pixels=Math.max(1,Math.floor(Math.min(width/(cols*advance),height/(lines.length*1.3))));
  span.style.fontSize=pixels+'px';
}
function fitDisplay(){fitTitle();if(!titleText)$('story').scrollTop=0;}
function formatWatchTime(text){
  return text.replace(/(The time is\s*\.\.\.\s*)(\d{1,2})[ \t]+(\d{1,2})\b[ \t]*/gi,(match,label,hour,minute,offset,source)=>{
    if(Number(hour)>23||Number(minute)>59)return match;
    const next=source[offset+match.length];
    return label+hour.padStart(2,'0')+':'+minute.padStart(2,'0')+(next&&next!=='\n'&&next!=='\r'?'\n':'');
  });
}
function tiHistory(raw,normalPrompt){
  const chunks=raw.split(/(?=What shall I do\?)/i);
  let opening=chunks.shift()||'';
  // The TI clears its load/restore dialogue when the adventure begins.
  if(/Reading DEATHWHEEL\.sav_\d/.test(opening))opening=opening.replace(/^[\s\S]*Reading DEATHWHEEL\.sav_\d[^\n]*\n/i,'');
  else opening=opening.replace(/^[\s\S]*Want to restore a previously saved game, Y\/N\? N\s*/i,'');
  if(normalPrompt&&/^What shall I do\?\s*$/i.test(chunks.at(-1)||''))chunks.pop();
  return [...chunks.reverse().map(chunk=>chunk.trim()),opening.trim()].filter(Boolean).join('\n\n');
}
function showGameText(data){
  const title=!data.windows[1]&&/^====\[ Bunyon/.test(data.windows[0]);
  $('screen').dataset.title=String(title);$('room').textContent=data.windows[1].trim();
  const gameplay=!!data.windows[1].trim()&&/What shall I do\?/i.test(data.windows[0]);
  $('screen').dataset.gameplay=String(gameplay);
  $('prompt').textContent=gameplay&&data.kind===2?'What shall I do?':'>';
  titleText='';
  if(title){
    // Bunyon's added banner/footer are credited below; display the original
    // game title's own lines and dot border without wrapping or scrolling.
    titleText=data.windows[0].replace(/^====\[ Bunyon[^\n]*\n/,'').replace(/^=+\[ PRESS ENTER \]=+\s*$/m,'').trimEnd();
    const span=document.createElement('span');span.textContent=titleText;$('story').replaceChildren(span);$('story').scrollTop=0;
  }else{$('story').textContent=formatWatchTime(gameplay?tiHistory(data.windows[0],data.kind===2):data.windows[0]);$('story').scrollTop=0;}
}
function notify(text){$('status').textContent=text;}
function fail(error){$('error').textContent=String(error.message||error);}
function readSaves(){try{const data=JSON.parse(localStorage.getItem(STORE)||'[]'),used=new Set();if(!Array.isArray(data)||data.length>10)throw Error('Invalid save list');for(const s of data){if(!Number.isInteger(s.slot)||s.slot<0||s.slot>9||used.has(s.slot)||!Array.isArray(s.bytes)||!s.bytes.length||s.bytes.length>4096||s.bytes.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('Invalid saved slot');used.add(s.slot);}return data;}catch(error){fail('Saved slots could not be read. Existing storage has not been changed. Back up browser data before proceeding.');return null;}}
function buttons(){for(const id of ['command','enter','save'])$(id).disabled=!kind;$('save').disabled=kind!==2;$('restart').disabled=!worker;$('export').disabled=!slots.length;document.querySelectorAll('[data-command]').forEach(b=>b.disabled=kind!==2);}
function submit(text){
  if(!kind)return;const mode=kind;kind=0;buttons();
  if(mode===2&&text.trim()){history.push(text);history=history.slice(-100);historyIndex=history.length;}
  $('command').value='';worker.postMessage({type:'input',text});
}
function updateSaves(saved){
  slots=saved;$('export').disabled=!slots.length;
  try{localStorage.setItem(STORE,JSON.stringify(slots));}catch(error){fail('Browser save storage is unavailable. Use Back up saves to keep a downloaded copy.');}
}
function start(){
  const saved=readSaves();if(saved===null)return;
  document.body.classList.add('session-started');document.body.classList.toggle('game-only',$('playView').value==='game');closeGameMenu();window.scrollTo(0,0);
  worker?.terminate();kind=0;running=true;$('error').textContent='';$('choices').replaceChildren();$('start').disabled=true;notify('Loading the built-in interpreter…');buttons();
  worker=new Worker('./engine-worker.js?v=clock-1',{type:'module'});
  worker.onerror=error=>{running=false;kind=0;buttons();fail(error.message||'The interpreter could not start. Reload this page and try again.');$('start').disabled=false;};
  worker.onmessage=({data})=>{
    if(data.type==='error'){kind=0;running=false;buttons();fail(data.message);$('start').disabled=false;return;}
    if(!['prompt','ended'].includes(data.type))return;
    showGameText(data);
    if(data.saveSize)saveSize=data.saveSize;updateSaves(data.saves);
    kind=data.type==='prompt'?data.kind:0;running=data.type==='prompt';$('choices').replaceChildren();buttons();
    notify(kind===1?'Press a key or use a prompt button.':kind===2?'Type a command and press Enter.':'The interpreter has stopped. Use Restart / Restore to play again.');
    if(kind===1){
      const text=data.windows[0];
      let choices=/save game to load|save slot/i.test(text.slice(-450))?Array.from({length:10},(_,n)=>String(n)):/restore a previously saved game/i.test(text.slice(-180))?['Y','N']:['Enter'];
      if(choices.length===10)choices.push('Escape');
      for(const key of choices){const b=document.createElement('button');b.textContent=key==='Escape'?'Esc — cancel':key;b.onclick=()=>submit(key);$('choices').append(b);}
    }
    requestAnimationFrame(fitDisplay);
    if(kind&&$('screen').dataset.title==='true')$('choices').firstElementChild?.focus({preventScroll:true});
    else if(kind)$('command').focus({preventScroll:true});else $('restart').focus({preventScroll:true});
  };
  worker.postMessage({type:'start',saves:saved});
}
$('start').onclick=start;
function closeGameMenu(){document.body.classList.remove('controls-open');$('gameMenu').setAttribute('aria-expanded','false');}
$('gameMenu').onclick=()=>{const open=document.body.classList.toggle('controls-open');$('gameMenu').setAttribute('aria-expanded',String(open));};
$('playView').onchange=()=>{document.body.classList.toggle('game-only',$('playView').value==='game');closeGameMenu();requestAnimationFrame(fitDisplay);};
$('showPage').onclick=()=>{$('playView').value='page';document.body.classList.remove('game-only');closeGameMenu();};
$('returnToGame').onclick=()=>{$('playView').value='game';document.body.classList.add('game-only');closeGameMenu();window.scrollTo(0,0);};
$('textSize').oninput=()=>{const size=Number($('textSize').value);$('screen').style.setProperty('--play-text-size',size+'px');$('textSizeValue').textContent=size+' px';};
$('roomSize').oninput=()=>{const size=Number($('roomSize').value);$('screen').style.setProperty('--room-share',size+'%');$('roomSizeValue').textContent=size+'%';};
$('resetDisplay').onclick=()=>{$('screen').style.removeProperty('--play-text-size');$('screen').style.removeProperty('--room-share');$('textSize').value='32';$('roomSize').value='35';$('textSizeValue').textContent='Automatic';$('roomSizeValue').textContent='Automatic';};
for(const link of document.querySelectorAll('a[href^="instructions.html"]'))link.addEventListener('click',event=>{if(event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;event.preventDefault();const url=new URL(link.href);url.searchParams.set('refresh',String(Date.now()));window.open(url.href,'_blank','popup=yes,width=900,height=800,noopener,noreferrer');});
$('restart').onclick=()=>{if(!running||confirm('Restart Death Wheel? Unsaved progress will be lost. Saved slots are kept.'))start();};
$('save').onclick=()=>{closeGameMenu();submit('SAVE GAME');};
$('commandForm').onsubmit=event=>{event.preventDefault();submit(kind===1?'Enter':$('command').value);};
$('command').onkeydown=event=>{
  if(event.ctrlKey||event.altKey||event.metaKey||event.isComposing||event.repeat)return;
  if(kind===1&&(event.key.length===1||['Enter','Escape'].includes(event.key))){event.preventDefault();submit(event.key);return;}
  if(kind===2&&['ArrowUp','ArrowDown'].includes(event.key)){event.preventDefault();historyIndex=Math.max(0,Math.min(history.length,historyIndex+(event.key==='ArrowUp'?-1:1)));$('command').value=history[historyIndex]||'';}
};
document.addEventListener('keydown',event=>{if(!event.defaultPrevented&&!event.repeat&&!event.ctrlKey&&!event.altKey&&!event.metaKey&&!event.isComposing&&kind===1&&$('screen').dataset.title==='true'&&event.key==='Enter'){event.preventDefault();submit('Enter');}});
document.querySelectorAll('[data-command]').forEach(b=>b.onclick=()=>submit(b.dataset.command));
$('fullscreen').onclick=async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else {if(!worker)start();await $('monitor').requestFullscreen();}}catch(error){fail('Full screen is unavailable. Use your browser’s full-screen option.');}};
$('export').onclick=()=>{
  const data={format:'foxware.deathwheel.saves',version:1,game:'5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563',slots};
  const link=document.createElement('a'),url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));link.href=url;link.download='Death-Wheel-save-slots.json';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
$('import').onchange=async()=>{
  try{
    const file=$('import').files[0];if(!file)return;if(file.size>100000)throw Error('Save backup is too large.');
    const data=JSON.parse(await file.text()),incoming=data.slots;
    if(data.format!=='foxware.deathwheel.saves'||data.version!==1||data.game!=='5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563'||!Array.isArray(incoming)||incoming.length>10)throw Error('Not a Death Wheel browser save backup.');
    if(!saveSize)throw Error('Start the interpreter once before importing saves.');
    const used=new Set();for(const s of incoming){if(!Number.isInteger(s.slot)||s.slot<0||s.slot>9||used.has(s.slot)||!Array.isArray(s.bytes)||s.bytes.length!==saveSize||s.bytes.some(n=>!Number.isInteger(n)||n<0||n>255))throw Error('Invalid saved slot; nothing was imported.');used.add(s.slot);}
    const existing=readSaves();if(existing===null)return;
    if(existing.some(s=>used.has(s.slot))&&!confirm('Replace occupied slots with the imported saves? Other saved slots will be kept.'))return;
    if(running&&!confirm('Import saves and return to the restore prompt? Unsaved adventure progress will be lost. Saved slots not being replaced are kept.'))return;
    updateSaves([...existing.filter(s=>!used.has(s.slot)),...incoming]);start();notify('Save slots imported. Continue through the title screen, choose Y, then select your slot.');
  }catch(error){fail(error);}finally{$('import').value='';}
};
slots=readSaves()||[];buttons();$('textSize').value='32';$('textSizeValue').textContent='Automatic';
new ResizeObserver(fitDisplay).observe($('story'));
document.fonts.ready.then(fitDisplay);window.addEventListener('resize',fitDisplay);

function clearLocalData(action){FoxwareLocalData.open(action,{beforeClear:()=>{if(worker){worker.onmessage=null;worker.onerror=null;worker.terminate();worker=null;}running=false;kind=0;},afterClear:()=>location.reload()});}
$('clearOtherData').onclick=()=>clearLocalData('deathwheel-other');
$('deleteSaveData').onclick=()=>clearLocalData('deathwheel-saves');
