import server, os, json, subprocess, sys
from unittest.mock import patch
from pathlib import Path
os.chdir(Path(__file__).parent)
def test_offline():
    rows=[dict(name='platform/xGPU',resource_type='free')]
    calls=[]
    def fake(path,post=False,**kw):
        if post:
            calls.append(path)
            return {}
        if path=='users/me':return {'username':'demo'}
        if path=='studios/hardware':return {'hardware':rows}
        return dict(private=True,repo_name='demo',status='Stopped',hardware=rows[0]['name'],sdk_type='docker')
    args=dict(repo='demo',confirm=True)
    with patch.object(server,'api',fake),patch.dict(os.environ,{'MS_GPU_STUDIO':'demo'}):
        assert server.invoke('gpu_start',args)['submitted']=='deploy'
        assert server.invoke('studio_stop',args)['submitted']=='stop'
        for name,t in [('platform/xGPU','paid'),('platform/2v-cpu-8g-mem','free'),('paid/xGPU','free')]:
            rows[0].update(name=name,resource_type=t)
            try:server.invoke('gpu_start',args)
            except server.Denied:pass
            else:raise AssertionError()
        assert calls==['studios/demo/demo/deploy','studios/demo/demo/stop']
    print('mock lifecycle and refusal: OK')
def test_stdio():
    cfg=json.loads(Path('mcp.json').read_text())['mcpServers']['modelscope-gpu']
    reqs=[('initialize',{'protocolVersion':'2025-06-18'}),('tools/list',{}),('tools/call',{'name':'gpu_check'})]
    payload=''.join(json.dumps(dict(jsonrpc='2.0',id=i,method=m,params=p))+chr(10) for i,(m,p) in enumerate(reqs))
    proc=subprocess.run([cfg['command'],*cfg['args']],input=payload,capture_output=True,text=True,timeout=85,check=True)
    a,b,c=[json.loads(l)['result'] for l in proc.stdout.splitlines()]
    assert a['protocolVersion']=='2025-06-18' and len(b['tools'])==5 and not c['isError']
    print(c['content'][0]['text'])
test_offline()
if '--live' in sys.argv:test_stdio()
from studio import match, result, CPU
assert match([dict(name=CPU,resource_type='free',supported_sdk_types=['docker'])])
assert not match([dict(name=CPU,resource_type='paid',supported_sdk_types=['docker'])])
assert not server.free_gpu(dict(name='platform/xGPU',resource_type='free',cost_after_discount=1))
with patch('studio.api',return_value={'logs':['MSJOBold=88','MSJOBnew=385\n']}):
    assert result('demo','MSJOBnew')=='385'
    assert result('demo','MSJOBother') is None
