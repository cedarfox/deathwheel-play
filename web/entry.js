/* SPDX-License-Identifier: GPL-3.0-only */
'use strict';
document.getElementById('clearOtherData').onclick=()=>FoxwareLocalData.open('deathwheel-other',{afterClear:()=>location.reload()});
document.getElementById('deleteSaveData').onclick=()=>FoxwareLocalData.open('deathwheel-saves',{afterClear:()=>location.reload()});

for(const link of document.querySelectorAll('a[href^="instructions.html"]'))link.addEventListener('click',event=>{if(event.button!==0||event.ctrlKey||event.metaKey||event.shiftKey||event.altKey)return;event.preventDefault();const url=new URL(link.href);url.searchParams.set('refresh',String(Date.now()));window.open(url.href,'_blank','popup=yes,width=900,height=800,noopener,noreferrer');});
