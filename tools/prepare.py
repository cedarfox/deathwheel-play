"""Copy verified preservation data and separately licensed interpreter sources."""
from pathlib import Path
import hashlib, shutil
root=Path(__file__).resolve().parents[1]
work=root.parent
upstream=work/'bunyon-v05-upgrade/upstream'
shutil.copytree(upstream,root/'source/upstream',dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git'))
shutil.copy(work/'bunyon-v05-upgrade/frontend/garglk/glk.h',root/'source/frontend/garglk/glk.h')
game=work/'foxware-deathwheel/DeathWheel/game/DEATHWHEEL'
assert hashlib.sha256(game.read_bytes()).hexdigest()=='5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563'
(root/'web/game').mkdir(exist_ok=True)
shutil.copy(game,root/'web/game/DEATHWHEEL')
shim=work/'deathwheel-browser-tooling/browser_wasi_shim'
shutil.copytree(shim/'dist',root/'web/vendor/wasi',dirs_exist_ok=True)
metadata=root/'web/vendor/wasi/tsconfig.tsbuildinfo'
if metadata.exists():metadata.unlink()
for name in ['LICENSE-MIT','LICENSE-APACHE','download-record.json']:
    shutil.copy(shim/name,root/'web/vendor/wasi'/name)
shutil.copy(upstream/'LICENSE',root/'web/vendor/BUNYON-GPL-3.0.txt')
print('Original game data verified; upstream Bunyon and WASI notices copied.')
