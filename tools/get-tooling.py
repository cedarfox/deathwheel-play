"""Fetch pinned development tools from npm; no external runtime downloads."""
from pathlib import Path
from urllib.request import urlopen
import hashlib, io, json, tarfile

root=Path(__file__).resolve().parents[2]/'deathwheel-browser-tooling'
root.mkdir(exist_ok=True)
for name,version in [('binaryen','132.0.0'),('@bjorn3/browser_wasi_shim','0.4.2')]:
    metadata=json.load(urlopen('https://registry.npmjs.org/'+name+'/'+version))
    data=urlopen(metadata['dist']['tarball']).read()
    destination=root/name.split('/')[-1]
    destination.mkdir(exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(data),mode='r:gz') as archive:
        for member in archive.getmembers():
            relative=Path(*Path(member.name).parts[1:])
            if not member.isfile() or not relative.parts:continue
            target=(destination/relative).resolve()
            if not target.is_relative_to(destination.resolve()):raise ValueError('Unsafe archive path')
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(archive.extractfile(member).read())
    record={'package':name,'version':metadata['version'],'url':metadata['dist']['tarball'],'sha256':hashlib.sha256(data).hexdigest(),'gitHead':metadata.get('gitHead')}
    (destination/'download-record.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(json.dumps(record))
    if name=='@bjorn3/browser_wasi_shim':
        source=urlopen('https://codeload.github.com/bjorn3/browser_wasi_shim/tar.gz/'+metadata['gitHead']).read()
        target_root=Path(__file__).resolve().parents[1]/'source/vendor/browser-wasi-shim'
        target_root.mkdir(parents=True,exist_ok=True)
        with tarfile.open(fileobj=io.BytesIO(source),mode='r:gz') as archive:
            for member in archive.getmembers():
                relative=Path(*Path(member.name).parts[1:])
                if not member.isfile() or not relative.parts:continue
                target=(target_root/relative).resolve()
                if not target.is_relative_to(target_root.resolve()):raise ValueError('Unsafe source archive path')
                target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(archive.extractfile(member).read())
        (target_root/'NPM-SOURCE.json').write_text(json.dumps(record,indent=2),encoding='utf-8')
