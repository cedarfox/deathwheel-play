/* Copyright 2026 Mark Fox / Foxware. SPDX-License-Identifier: GPL-3.0-only.
 * Scoped local-data controls. Never uses Storage.clear() or touches other games. */
(function(global){
  'use strict';
  const CLASSIC='foxware.mythlegend095.browser.v1',WORLD='foxware.mythlegend.reconstructed.01.world',SAVES='foxware.deathwheel.browser.v1.saves';
  const GAME='5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563';
  const guards=new Map();
  function guard(namespace){
    if(guards.has(namespace))return guards.get(namespace);
    let release=null,held=false,ready=Promise.resolve();
    const g={namespace,get ready(){return ready;},async release(){if(release){release();release=null;}await g.finished;},claim(){
      if(!navigator.locks){ready=Promise.resolve();g.finished=ready;return;}
      let signal;ready=new Promise(r=>{signal=r;});
      g.finished=navigator.locks.request(namespace+'.local-data.activity',{mode:'shared'},async()=>{held=true;signal();await new Promise(r=>{release=r;});held=false;}).catch(()=>{signal();});
    }};
    guards.set(namespace,g);g.claim();global.addEventListener('pagehide',()=>{if(release)release();},{once:true});return g;
  }
  function download(filename,text){
    const url=URL.createObjectURL(new Blob([text],{type:'application/json'})),a=document.createElement('a');a.href=url;a.download=filename;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),60000);
  }
  function matches(kind,key){
    if(kind==='mythlegend')return key.startsWith('foxware.mythlegend095.')||key.startsWith('foxware.mythlegend.reconstructed.');
    if(kind==='deathwheel-other')return key.startsWith('foxware.deathwheel.')&&key!==SAVES;
    return key===SAVES;
  }
  function entries(kind,includeSaves=true){
    const list=[];
    for(const [area,store] of [['local',localStorage],['session',sessionStorage]]){
      for(let i=0;i<store.length;i++){const key=store.key(i);if(matches(kind,key)||kind==='deathwheel-other'&&includeSaves&&key===SAVES)list.push({area,key,value:store.getItem(key)});}
    }
    return list.sort((a,b)=>(a.area+':'+a.key).localeCompare(b.area+':'+b.key));
  }
  function backup(entry){
    if(entry.key===SAVES){
      try{const slots=JSON.parse(entry.value??'[]');if(!Array.isArray(slots))throw Error('Not slots');return {label:'Death Wheel numbered saves',filename:'Death-Wheel-save-slots.json',text:JSON.stringify({format:'foxware.deathwheel.saves',version:1,game:GAME,slots},null,2)};}
      catch{return {label:'Death Wheel save data (raw recovery copy)',filename:'Death-Wheel-raw-save-data.json',text:entry.value};}
    }
    const classic=entry.key===CLASSIC,world=entry.key===WORLD;
    return {label:classic?'Classic 0.95 checkpoint, Guild and settings':world?'Reconstructed world, accounts and records':'Other '+(entry.key.startsWith('foxware.mythlegend')?'MythLegend':'Death Wheel')+' data',filename:classic?'MythLegend095-before-clear.json':world?'MythLegend-Reconstructed-before-clear-world.json':entry.key.replace(/[^a-zA-Z0-9_.-]/g,'_')+'-before-clear.json',text:entry.value};
  }
  const el=(name,text,cls)=>{const e=document.createElement(name);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;};
  function open(kind,options={}){
    if(!['mythlegend','deathwheel-other','deathwheel-saves'].includes(kind))throw Error('Unknown local-data action');
    const previous=document.querySelector('.game-data-dialog');if(previous){previous.close();previous.remove();}
    const myth=kind==='mythlegend',namespace=myth?'foxware.mythlegend':'foxware.deathwheel',own=guards.get(namespace);
    const dialog=el('dialog',undefined,'game-data-dialog');dialog.dataset.theme=myth?'mythlegend':'deathwheel';
    const heading=el('div',undefined,'game-data-heading'),title=el('h2',myth?'Clear MythLegend local data?':kind==='deathwheel-other'?'Clear Death Wheel data — keep saves?':'Delete Death Wheel saves?');
    const close=el('button','Close ×');close.type='button';close.addEventListener('click',()=>dialog.close());heading.append(title,close);dialog.append(heading);
    const body=el('div',undefined,'game-data-body');dialog.append(body);
    const warning=el('p',myth?'WARNING: Erases locally stored data for BOTH MythLegend editions: Classic checkpoint, Guild and settings, plus the Reconstructed world, accounts, characters, history, messages, maps and rules.':kind==='deathwheel-other'?'WARNING: Stops the current unsaved adventure and resets the display and other Death Wheel data. Every numbered Death Wheel save slot is kept unchanged.':'WARNING: Permanently removes every numbered Death Wheel save slot stored in this browser. The current unsaved adventure will also stop. Other Death Wheel settings are kept.','game-data-warning');
    body.append(warning,el('p',myth?'Death Wheel and unrelated site data are not affected. Downloaded backup files are not deleted.':'MythLegend and unrelated site data are not affected. Downloaded backup files are not deleted.'));
    body.append(el('p','Close other '+(myth?'MythLegend':'Death Wheel')+' game tabs before continuing. An older open game could otherwise save its data again.'));
    if(!myth)body.append(el('p','The save backup includes numbered saves, not the current unsaved adventure. Cancel and use Save game first if you want to keep your current unsaved adventure.'));
    let snapshot,files;
    try{
      snapshot=entries(kind);files=snapshot.map(backup);
      if(!myth&&!snapshot.some(e=>e.key===SAVES))files.unshift(backup({key:SAVES,value:null}));
    }catch(error){body.append(el('p','Cannot read browser storage: '+error.message,'game-data-warning'));(document.fullscreenElement||document.body).append(dialog);dialog.showModal();close.focus();return;}
    const deleting=snapshot.filter(e=>matches(kind,e.key)),backed=new Set();
    if(kind==='deathwheel-other'&&!deleting.length)body.append(el('p','This version currently stores only numbered saves. There are no extra stored settings to remove; this control still restarts the current session and resets the display.'));
    body.append(el('h3','1. Download a backup first'));
    const buttons=el('div',undefined,'game-data-backups');body.append(buttons);
    files.forEach((file,i)=>{
      const b=el('button','Back up '+file.label);b.type='button';b.addEventListener('click',()=>{try{download(file.filename,file.text);backed.add(i);b.textContent='Backup downloaded: '+file.label;update();}catch(error){status.textContent='Backup failed: '+error.message;}});buttons.append(b);
    });
    if(!files.length)buttons.append(el('p','No MythLegend data was found in this browser. There is nothing to erase.'));
    body.append(el('h3','2. Confirm after saving the backup'));
    const label=el('label',undefined,'game-data-ack'),ack=el('input');ack.type='checkbox';label.append(ack,document.createTextNode('I saved the downloaded backup'+(files.length>1?'s':'')+' and closed other '+(myth?'MythLegend':'Death Wheel')+' game tabs.'));body.append(label);
    const actions=el('div',undefined,'game-data-actions'),yes=el('button',myth?'Yes — erase MythLegend local data':kind==='deathwheel-other'?'Yes — clear data, keep numbered saves':'Yes — delete numbered saves','game-data-danger'),cancel=el('button','Cancel — keep my data'),status=el('p',undefined,'game-data-status');
    yes.type=cancel.type='button';status.setAttribute('role','status');status.setAttribute('aria-live','polite');actions.append(yes,cancel);body.append(actions,status);
    let busy=false,done=false,invalid=false;
    function update(){yes.disabled=busy||done||invalid||!ack.checked||backed.size!==files.length||(myth&&!snapshot.length);}
    ack.addEventListener('change',update);cancel.addEventListener('click',()=>dialog.close());
    yes.addEventListener('click',async()=>{
      if(yes.disabled)return;busy=true;update();let released=false,success=false;
      const perform=async()=>{
        if(!dialog.open)return;
        if(navigator.locks&&myth){const q=await navigator.locks.query();if(q.held.some(l=>l.name.startsWith(WORLD+'.character.')))throw Error('Close the other Reconstructed player tabs, then try again.');}
        const erase=()=>{
          if(!dialog.open)return;
          if(JSON.stringify(entries(kind))!==JSON.stringify(snapshot)){invalid=true;throw Error('The stored data changed after the backup. Cancel, reopen this control, and download a fresh backup.');}
          options.beforeClear?.();
          const removed=[];
          try{for(const e of deleting){const store=e.area==='local'?localStorage:sessionStorage;store.removeItem(e.key);removed.push(e);}}
          catch(error){for(const e of removed){try{(e.area==='local'?localStorage:sessionStorage).setItem(e.key,e.value);}catch{}}throw error;}
          success=done=true;ack.disabled=true;buttons.querySelectorAll('button').forEach(b=>b.disabled=true);cancel.textContent='Close';
          status.textContent=myth?'MythLegend local data cleared. Choose an edition to start from scratch.':kind==='deathwheel-other'?'Death Wheel data cleared. Numbered saves were kept.':'Death Wheel numbered saves deleted.';
        };
        if(myth&&navigator.locks)await navigator.locks.request(WORLD+'.write',erase);else erase();
      };
      try{
        if(own){await own.ready;await own.release();released=true;}
        if(navigator.locks)await navigator.locks.request(namespace+'.local-data.activity',{mode:'exclusive',ifAvailable:true},async lock=>{if(!lock)throw Error('Another '+(myth?'MythLegend':'Death Wheel')+' game tab is open. Close it, then try again.');await perform();});
        else await perform();
        if(success)options.afterClear?.();
      }catch(error){status.textContent='Clear did not complete. '+error.message;}
      finally{if(released&&!success)own.claim();busy=false;update();}
    });
    dialog.addEventListener('keydown',event=>event.stopPropagation());dialog.addEventListener('close',()=>dialog.remove(),{once:true});
    (document.fullscreenElement||document.body).append(dialog);update();dialog.showModal();cancel.focus();return dialog;
  }
  global.FoxwareLocalData={open,guard};
  const game=document.currentScript?.dataset.game;
  if(game){guard('foxware.'+game);global.addEventListener('pageshow',event=>{if(event.persisted)location.reload();});}
})(window);
