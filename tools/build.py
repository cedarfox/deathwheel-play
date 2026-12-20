"""Build Bunyon 0.5 for WebAssembly/WASI with asynchronous browser input."""
from pathlib import Path
import argparse, os, subprocess
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--zig',type=Path,default=root.parent/'bunyon-v05-upgrade/compiler/zig-x86_64-windows-0.15.2/zig.exe')
parser.add_argument('--binaryen',type=Path,default=root.parent/'deathwheel-browser-tooling/binaryen/bin/wasm-opt')
args=parser.parse_args()
build=root/'build';build.mkdir(exist_ok=True)
env=os.environ.copy()
env['ZIG_GLOBAL_CACHE_DIR']=str(build/'global-cache')
env['ZIG_LOCAL_CACHE_DIR']=str(build/'local-cache')
# Keep preserved upstream files byte-for-byte; inject one dispatch hook into
# a temporary build copy. All unmatched game rules retain upstream behavior.
interp=(root/'source/upstream/interp.c').read_text(encoding='utf-8')
anchor='int run_code_chunk(uint8_t *code_chunk)\n{'
assert interp.count(anchor)==1,'Upstream dispatch signature changed'
interp='#include "clock-fix.h"\n'+interp.replace(anchor,anchor+'\n\tint fixed=dw_clock_override(code_chunk);\n\tif(fixed>=0)return fixed;',1)
patched=build/'interp-browser.c';patched.write_text(interp,encoding='utf-8')
sources=[root/'source/upstream'/name for name in ['main.c','rnd.c','msg.c','debug.c']]
sources.extend([patched,root/'source/frontend/clock-fix.c'])
subprocess.run([str(args.zig),'cc','-target','wasm32-wasi','-std=gnu11','-O2','-Wno-format-security',
    '-I'+str(root/'source/frontend'),'-I'+str(root/'source/upstream'),*map(str,sources),str(root/'source/frontend/browser.c'),
    '-Wl,--export=dw_async_data','-Wl,--export=dw_save_size','-Wl,-z,stack-size=262144','-o',str(build/'bunyon.wasm')],env=env,check=True)
subprocess.run(['node',str(args.binaryen),str(build/'bunyon.wasm'),'--asyncify','--pass-arg=asyncify-imports@env.dw_input',
    '--enable-bulk-memory','-o',str(root/'web/bunyon.wasm')],check=True)
print('Built web/bunyon.wasm')
