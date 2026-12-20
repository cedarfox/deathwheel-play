"""Create/configure only cedarfox/deathwheel-play using existing Git credentials.
Never print or store the credential. No existing repository is made public.
"""
import argparse,json,subprocess
from urllib.request import Request,urlopen
from urllib.error import HTTPError
parser=argparse.ArgumentParser();parser.add_argument('action',choices=['inspect','create','pages','status']);args=parser.parse_args()
result=subprocess.run(['git','credential','fill'],input='protocol=https\nhost=github.com\n\n',text=True,capture_output=True,check=True)
credential=dict(line.split('=',1) for line in result.stdout.splitlines() if '=' in line)
token=credential.get('password')
if not token:raise SystemExit('No existing GitHub credential is available.')
base='https://api.github.com';repo='/repos/cedarfox/deathwheel-play'
def api(path,method='GET',data=None):
    request=Request(base+path,method=method,data=json.dumps(data).encode() if data is not None else None,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28','User-Agent':'Foxware-preservation-build'})
    try:
        with urlopen(request) as response:return json.load(response)
    except HTTPError as error:
        if error.code==404:return None
        message=json.loads(error.read()).get('message','GitHub API request failed')
        raise SystemExit(f'GitHub {error.code}: {message}')
user=api('/user')
if user.get('login')!='cedarfox':raise SystemExit('Existing Git credential does not belong to cedarfox; no changes made.')
existing=api(repo)
if args.action=='create':
    if existing is not None:raise SystemExit('Repository already exists; nothing changed. Inspect it before using it.')
    existing=api('/user/repos','POST',{'name':'deathwheel-play','description':'Death Wheel (1985), by Harry James Fox / Foxware. Original TI-99/4A adventure data with a built-in browser interpreter, instructions and credits.','private':False,'auto_init':False,'has_wiki':False})
    print(json.dumps({'repository':existing['html_url'],'visibility':existing['visibility']}))
elif args.action=='pages':
    if not existing:raise SystemExit('The target repository does not exist.')
    pages=api(repo+'/pages')
    if not pages:pages=api(repo+'/pages','POST',{'build_type':'workflow'})
    print(json.dumps({'site':pages.get('html_url'),'build_type':pages.get('build_type'),'status':pages.get('status')}))
elif args.action=='status':
    pages=api(repo+'/pages');runs=api(repo+'/actions/runs?per_page=2')
    print(json.dumps({'pages':None if not pages else {'url':pages.get('html_url'),'status':pages.get('status')},'runs':[] if not runs else [{k:r.get(k) for k in ['id','status','conclusion','html_url','head_sha']} for r in runs.get('workflow_runs',[])]}))
else:
    print(json.dumps({'account':user['login'],'repository':None if not existing else {'url':existing['html_url'],'visibility':existing['visibility'],'default_branch':existing['default_branch']}}))
