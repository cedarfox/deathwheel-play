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
sources=[root/'source/upstream'/name for name in ['main.c','rnd.c','msg.c','interp.c','debug.c']]
subprocess.run([str(args.zig),'cc','-target','wasm32-wasi','-std=gnu11','-O2','-Wno-format-security',
    '-I'+str(root/'source/frontend'),'-I'+str(root/'source/upstream'),*map(str,sources),str(root/'source/frontend/browser.c'),
    '-Wl,--export=dw_async_data','-Wl,--export=dw_save_size','-Wl,-z,stack-size=262144','-o',str(build/'bunyon.wasm')],env=env,check=True)
subprocess.run(['node',str(args.binaryen),str(build/'bunyon.wasm'),'--asyncify','--pass-arg=asyncify-imports@env.dw_input',
    '--enable-bulk-memory','-o',str(root/'web/bunyon.wasm')],check=True)
print('Built web/bunyon.wasm')
