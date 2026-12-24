"""Package browser assets and complete matching source; preserve original data."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import hashlib,json,shutil,zipfile
root=Path(__file__).resolve().parents[1];web=root/'web'
compiler=root.parent/'bunyon-v05-upgrade/compiler/zig-x86_64-windows-0.15.2'
notices=web/'vendor/compiler-notices';notices.mkdir(parents=True,exist_ok=True)
for src,name in [(compiler/'LICENSE','Zig-MIT.txt'),*( (compiler/'lib/libc/wasi'/name,'WASI-'+name+'.txt') for name in ['LICENSE','LICENSE-MIT','LICENSE-APACHE','LICENSE-APACHE-LLVM']),
    (compiler/'lib/libc/wasi/libc-bottom-half/cloudlibc/LICENSE','cloudlibc-BSD.txt'),(compiler/'lib/libc/wasi/libc-top-half/musl/COPYRIGHT','musl-MIT.txt')]:
    shutil.copy(src,notices/name)
assert hashlib.sha256((web/'game/DEATHWHEEL').read_bytes()).hexdigest()=='5806710331461283dd7373994bbf7c9e19b37216e06276df7e80ecf839ee5563'
source_files=[]
for folder in ['source','tools','web','docs']:
    for path in (root/folder).rglob('*'):
        if not path.is_file() or any(p in ['__pycache__','.git','node_modules'] for p in path.parts):continue
        if path.suffix in ['.pyc','.wasm','.zip'] or path.name=='SHA256SUMS.txt':continue
        source_files.append(path)
source_files.extend(root/name for name in ['README.md','BUILD.md','LICENSE.txt','.gitignore','.gitattributes'])
with zipfile.ZipFile(web/'source.zip','w',zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(source_files):archive.write(path,'Death-Wheel-source/'+path.relative_to(root).as_posix())
class Refs(HTMLParser):
    def handle_starttag(self,tag,attrs):
        for name,value in attrs:
            if name not in ['src','href'] or not value:continue
            link=urlsplit(value)
            if link.scheme or link.netloc or not link.path:continue
            assert not link.path.startswith('/'),value
            assert (web/unquote(link.path)).is_file(),value
for page in web.glob('*.html'):Refs().feed(page.read_text(encoding='utf-8'))
manifest=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(web).as_posix()+'\n' for p in sorted(web.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.txt')
(web/'SHA256SUMS.txt').write_text(manifest,encoding='utf-8')
output=root.parents[1]/'outputs/Death-Wheel-Browser.zip'
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
    for path in sorted(web.rglob('*')):
        if path.is_file():archive.write(path,'Death-Wheel-Browser/'+path.relative_to(web).as_posix())
with zipfile.ZipFile(output) as archive:assert archive.testzip() is None
print(json.dumps({'output':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'source_files':len(source_files),'web_files':len(list(web.rglob('*')))},indent=2))
