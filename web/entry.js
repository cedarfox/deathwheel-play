/* SPDX-License-Identifier: GPL-3.0-only */
'use strict';
document.getElementById('clearOtherData').onclick=()=>FoxwareLocalData.open('deathwheel-other',{afterClear:()=>location.reload()});
document.getElementById('deleteSaveData').onclick=()=>FoxwareLocalData.open('deathwheel-saves',{afterClear:()=>location.reload()});
