#!/usr/bin/env python3
"""Read-only localhost API regression; saves actual responses and traces, never fabricates QNX data."""
import argparse, copy, datetime, json, sys, urllib.request, urllib.error
from pathlib import Path

parser=argparse.ArgumentParser()
parser.add_argument('--port', type=int, default=8765)
parser.add_argument('--host-test', action='store_true', help='Explicit POSIX-only harness test; not native evidence')
a=parser.parse_args()
root=Path(__file__).resolve().parents[1]
folder=root/'evidence'/('host-final' if a.host_test else 'qnx-final')/datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
folder.mkdir(parents=True, exist_ok=False)
base=f'http://127.0.0.1:{a.port}'
report=[]
def save(name,obj):
    (folder/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
def request(path,payload=None):
    req=urllib.request.Request(base+'/api/'+path, data=None if payload is None else json.dumps(payload).encode(), headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=120) as r: return r.status,json.load(r)
    except urllib.error.HTTPError as e: return e.code,json.loads(e.read())
def check(name,path,payload,condition,expected=200):
    try:
        code,data=request(path,payload);save(name,{'http_status':code,'response':data,'request':payload})
        if isinstance(data,dict) and isinstance(data.get('trace'),list):
            (folder/(name+'.jsonl')).write_text(''.join(json.dumps(row)+'\n' for row in data['trace']),encoding='utf-8')
            save(name+'-certificate',{'scenario':data['scenario_text'],'plan':data['selected'],'trace':data['trace']})
        ok=code==expected and bool(condition(data))
        detail='' if ok else str(data.get('error','Unexpected response; inspect saved JSON'))
    except Exception as e:
        ok=False;detail=str(e);save(name+'-error',{'error':detail})
    report.append({'test':name,'pass':ok,'detail':detail});save('report',report)
    print(('PASS' if ok else 'FAIL')+'  '+name+(' — '+detail if detail else ''),flush=True)
    return ok

def load(name):
    lines=(root/'scenarios'/(name+'.txt')).read_text().splitlines(); _,slots,available,delay,_=lines[0].split()
    jobs=[]
    for line in lines[1:]:
        ident,*values=line.split();jobs.append(dict(id=ident,**dict(zip(('ready','deadline','duration','mask','value','mandatory'),map(int,values)))))
    return {'slots':int(slots),'available':int(available),'delay':int(delay),'jobs':jobs}

mode='host' if a.host_test else 'qnx'; platform='posix-host' if a.host_test else 'qnx-native-pulse'
print('Evidence directory:',folder,flush=True)
if not check('target','status',None,lambda d:d['connected'] is True and d['mode']==mode and (a.host_test or d['target'].startswith('QNX ') and ' 8.0.' in d['target'])):
    sys.exit(1)
for name,value in [('balanced',160),('default',90),('compatibility',160),('buffer_loss',90)]:
    check('plan-'+name,'compile',{'scenario':load(name)},lambda d,v=value:d['selected']['verified'] is True and d['selected']['value']==v)
blocked={'scenario':load('blocked')}
check('plan-blocked','compile',blocked,lambda d:d['selected']['feasible'] is False)
check('run-blocked-refused','run',blocked,lambda d:'No verified policy' in d['error'],400)
balanced={'scenario':load('balanced')}
for i in range(4):
    check('robust-profile-'+str(i),'compile',{**balanced,'robust':True,'profile':i},lambda d:d['robust']['feasible'] and len(d['robust']['profiles'])==4 and d['selected']['verified'] and d['selected']['value']==90 and d['selected']['admitted']==['WAFER_A'])

def valid_run(d,stress,expected_jobs):
    t=d['trace'];s=t[-1]
    return (s['platform']==platform and s['valid'] is True and s.get('lease_mode')=='renewable-shared' and s.get('heartbeats',0)>=4 and s['stress'] is stress and d['trace_check']['valid'] is True and t[0]['event']=='COORDINATOR_KILLED' and sorted(e['job'] for e in t if e.get('event')=='BUFFER_CAPTURE')==expected_jobs)
for stress in (False,True):
    for repeat in range(1,4):
        check(('stress' if stress else 'normal')+'-'+str(repeat),'run',{**balanced,'tick_ms':100,'stress':stress},lambda d,s=stress:valid_run(d,s,['WAFER_A','WAFER_B']))
check('robust-buffer-loss-run','run',{**balanced,'robust':True,'profile':2,'tick_ms':100,'stress':False},lambda d:valid_run(d,False,['WAFER_A']))
check('atlas','atlas',balanced,lambda d:d['platform']==mode and len(d['cells'])==63 and all(c['feasible']==c['verified'] for c in d['cells']) and any(c['verified'] for c in d['cells']) and any(not c['verified'] for c in d['cells']))
check('benchmark','benchmark',{'count':3000},lambda d:d['cases']==3000 and d['seed']==42 and d['invariant_failures']==0 and d['exact_utility']>=d['greedy_utility'])
passed=sum(r['pass'] for r in report);print(f'FINAL: {passed}/{len(report)} passed ({mode})\nEvidence: {folder}',flush=True)
sys.exit(0 if passed==len(report) else 1)
