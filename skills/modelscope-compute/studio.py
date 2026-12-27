import argparse, base64, hashlib, json, re, secrets, sys, time
import urllib.request as web
from pathlib import Path
from server import api, secret, invoke, NoRedirect, Denied

HERE = Path(__file__).resolve().parent
CPU = 'platform/2v-cpu-8g-mem'
DOCKER = b"""FROM python:3.11-slim
WORKDIR /app
COPY runner.py task.py input.json nonce ./
EXPOSE 7860
CMD ["python","-u","runner.py"]
"""

def require(ok,msg):
    if not ok: raise Denied(msg)

def submit(url,body,legacy=False):
    k=secret()
    headers={'Authorization':'Bearer '+k,'Content-Type':'application/json'}
    if legacy:headers['Cookie']='m_session_id='+k
    req=web.Request('https://modelscope.cn/'+url,json.dumps(body).encode(),headers)
    with web.build_opener(NoRedirect).open(req,timeout=45) as res:
        d=json.load(res)
    require(d.get('Success' if legacy else 'success') is True,'check Studio status')

def upload(path,files):
    actions=[dict(action='create',path=n,type='normal',size=len(b),sha256='',
             content=base64.b64encode(b).decode(),encoding='base64') for n,b in files.items()]
    submit('api/v1/repos/'+path+'/commit/master',dict(actions=actions,commit_message='Run private CPU task'),True)

def match(rows):
    return any(r['name']==CPU and r['resource_type']=='free' and 'docker' in r.get('supported_sdk_types',[]) for r in rows)

def status(path):
    d=api(path)
    require(d.get('private') is True and d.get('hardware')==CPU and d.get('sdk_type')=='docker','verify target')
    return d['status']

def result(path,nonce):
    lines=api(path+'/logs/run',page_num=1,page_size=100)['logs']
    for line in lines:
        m=re.search(re.escape(nonce)+r'=(-?[0-9]+(?:[.][0-9]+)?|ERROR)(?=\s|$)',str(line))
        if m:
            require(m[1]!='ERROR','review task inputs')
            return m[1]

def shutdown(path):
    for _ in range(24):
        try:
            phase=status(path)
            if phase in ['Stopped','Initialized']:return phase
            if phase!='Stopping':api(path+'/stop',post=True)
        except Exception: pass
        time.sleep(5)
    raise Denied('verify stop via studio_status')

def run(a):
    owner=api('users/me')['username']
    require(re.fullmatch(r'[a-zA-Z0-9_.-]+',owner),'owner')
    require(match(api('studios/hardware',sdk_type='docker')['hardware']),'check free CPU capacity')
    nonce='MSJOB'+secrets.token_hex(8)
    repo='msjob-'+nonce[5:]
    path='studios/'+owner+'/'+repo
    files={'runner.py':(HERE/'runner.py').read_bytes(),'task.py':a.script.read_bytes(),
           'input.json':a.data.read_bytes(),'Dockerfile':DOCKER,'nonce':nonce.encode()}
    require(sum(map(len,files.values()))<1024*1024,'keep payload below 1 MiB')
    json.loads(files['input.json'])
    compile(files['task.py'],'task.py','exec')
    a.out.mkdir(parents=True,exist_ok=False)
    record=dict(repo=repo,nonce=nonce,hardware=CPU,sha256={n:hashlib.sha256(b).hexdigest() for n,b in files.items()})
    def save():
        temp=a.out/'receipt.tmp'
        temp.write_text(json.dumps(record,indent=2))
        temp.replace(a.out/'receipt.json')
    save()
    print(repo,flush=True)
    submit('openapi/v1/studios',dict(owner=owner,repo_name=repo,display_name=repo,
           description='Private CPU task',visibility='private',sdk_type='docker',hardware=CPU))
    require(status(path)=='Initialized','verify new private Studio')
    try:
        upload(path,files)
        if status(path)=='Initialized':
            require(match(api('studios/hardware',sdk_type='docker',studio=owner+'/'+repo)['hardware']),'check free CPU tier')
            api(path+'/deploy',post=True)
        prev=''
        for _ in range(60):
            phase=status(path)
            if phase!=prev:print(phase,flush=True);prev=phase
            if phase=='Running':
                v=result(path,nonce)
                if v is not None:
                    record['result']=v
                    save()
                    print('result',v,flush=True)
                    return
            require(phase not in ('Stopped','Failed','BuildFailed','DeployFailed'),'check build log')
            time.sleep(6)
        raise Denied('check task status')
    finally:
        record['final']=shutdown(path)
        save()
        print(record['final'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    sub=p.add_subparsers(dest='op',required=True)
    for op in ('check','status','logs','stop','gpu-start','run'):
        q=sub.add_parser(op)
        if op=='run':
            q.add_argument('--script',type=Path,default=HERE/'sample.py')
            q.add_argument('--data',type=Path,default=HERE/'sample.json')
            q.add_argument('--out',type=Path,required=True)
        elif op!='check':
            q.add_argument('repo')
            if op in ('stop','gpu-start'):q.add_argument('--confirm',action='store_true',required=True)
    a=p.parse_args()
    try:
        if a.op=='run':run(a)
        else:
            op={'check':'gpu_check','status':'studio_status','logs':'studio_logs','stop':'studio_stop','gpu-start':'gpu_start'}[a.op]
            print(json.dumps(invoke(op,vars(a)),ensure_ascii=False))
    except Exception as e:
        sys.exit(str(e) if isinstance(e,Denied) else type(e).__name__+' '+str(getattr(e,'code','')))
