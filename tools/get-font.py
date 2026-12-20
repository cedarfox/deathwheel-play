"""Acquire the credited TI-99/4A pixel font and its separate CC BY-SA terms."""
from pathlib import Path
from urllib.request import Request,build_opener,HTTPCookieProcessor
from http.cookiejar import CookieJar
import io,zipfile,hashlib,json
root=Path(__file__).resolve().parents[1]
url='https://fontstruct.com/font_archives/download/920541?wrapperFormat=0'
opener=build_opener(HTTPCookieProcessor(CookieJar()))
opener.open('https://fontstruct.com/fontstructions/download/920541').read()
data=opener.open(Request(url,headers={'User-Agent':'Mozilla/5.0','Referer':'https://fontstruct.com/fontstructions/download/920541'})).read()
if not data.startswith(b'PK'):raise ValueError('Font download did not return a ZIP')
with zipfile.ZipFile(io.BytesIO(data)) as archive:
    print(archive.namelist())
    fonts=[name for name in archive.namelist() if name.endswith('.ttf')]
    assert len(fonts)==1
    folder=root/'web/vendor/ti-font';folder.mkdir(exist_ok=True)
    (folder/'ti99.ttf').write_bytes(archive.read(fonts[0]))
    for name in archive.namelist():
        if name.lower().endswith('.txt'):(folder/Path(name).name).write_bytes(archive.read(name))
    (folder/'provenance.json').write_text(json.dumps({'title':'TI-99/4A','author':'sometimes99er','source':'https://fontstruct.com/fontstructions/show/920541/ti_99_4a','license':'https://creativecommons.org/licenses/by-sa/3.0/','modified':False,'download':url,'archive_sha256':hashlib.sha256(data).hexdigest()},indent=2),encoding='utf-8')
print('TI-99/4A font downloaded with separate license.')
