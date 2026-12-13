#!/usr/bin/env python3
"""Local-only dashboard: no package dependencies, no arbitrary command execution."""
import argparse, json, os, re, subprocess, tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from verify_trace import verify_trace
from qnx_bridge import QnxBridge
ROOT = Path(__file__).resolve().parents[1]
BIN = ROOT / 'build/moirai'
WEB = ROOT / 'web'
BRIDGE = None

def command(*args):
    if BRIDGE: return BRIDGE.command(*args)
    p = subprocess.run([str(BIN), *map(str,args)], capture_output=True, text=True, timeout=35)
    if p.returncode not in (0, 5):
        raise ValueError(p.stderr.strip() or 'Native command failed')
    return p.stdout

def number(v, lo, hi):
    if type(v) is not int or not lo <= v <= hi: raise ValueError(f'Expected integer {lo}..{hi}')
    return v

def serialize(s):
    slots=number(s['slots'],1,6); available=number(s['available'],0,(1<<slots)-1); delay=number(s['delay'],0,20)
    jobs=s['jobs']; number(len(jobs),1,6)
    lines=[f'MOIRAI1 {slots} {available} {delay} {len(jobs)}']; ids=set()
    for j in jobs:
        id=j['id'];
        if not isinstance(id,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,24}',id) or id in ids: raise ValueError('Invalid or duplicate wafer identifier')
        ids.add(id)
        fields=[number(j['ready'],0,100),number(j['deadline'],1,120),number(j['duration'],1,30),number(j['mask'],1,(1<<slots)-1),number(j['value'],1,10000),number(j['mandatory'],0,1)]
        lines.append(id+' '+' '.join(map(str,fields)))
    return '\n'.join(lines)+'\n'

def compile_request(payload, directory):
    s=payload['scenario']; file=directory/'scenario.txt'; file.write_text(serialize(s)); planfile=directory/'policy.txt'
    nominal=json.loads(command('plan',file,planfile)); result={'nominal':nominal,'selected':nominal,'scenario_text':file.read_text(),'robust':None,'profile_names':['Current state']}
    if payload.get('robust'):
        profiles=[s,dict(s,delay=min(20,s['delay']+1))]; names=['Current state','Robot +1 tick']
        for i in range(s['slots']):
            if s['available']&(1<<i): profiles.append(dict(s,available=s['available']&~(1<<i)));names.append(f'Buffer {i+1} unavailable')
        paths=[]
        for i,profile in enumerate(profiles):
            path=directory/f'profile{i}.txt';path.write_text(serialize(profile));paths.append(path)
        robust=json.loads(command('robust',*paths)); result['robust']=robust; result['profile_names']=names
        if robust['feasible']:
            index=number(payload.get('profile',0),0,len(paths)-1); selected=robust['profiles'][index]; result['selected']=selected; file.write_text(paths[index].read_text());result['scenario_text']=file.read_text()
            planfile.write_text(f"PLAN1 1 {selected['value']} {len(selected['transfers'])}\n"+''.join(f"{t['index']} {t['slot']} {t['start']} {t['end']}\n" for t in selected['transfers']))
        else: result['selected']={'feasible':False,'verified':False,'value':0,'admitted':[],'deferred':[j['id'] for j in s['jobs']],'transfers':[],'events':[],'nodes':0};planfile.write_text('PLAN1 0 0 0\n')
    result['policy_text']=planfile.read_text();return result,file,planfile

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, mime='application/json'):
        self.send_response(code);self.send_header('Content-Type',mime);self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
    def valid_host(self):
        return self.headers.get('Host','') in (f'127.0.0.1:{self.server.server_port}',f'localhost:{self.server.server_port}')
    def do_GET(self):
        if not self.valid_host(): return self.reply(403,b'{"error":"Local host required"}')
        path = urlsplit(self.path).path
        if path=='/api/status':
            try:
                target=BRIDGE.status() if BRIDGE else 'Local POSIX host'
                return self.reply(200,json.dumps({'mode':'qnx' if BRIDGE else 'host','target':target,'connected':True}).encode())
            except (ValueError,OSError,subprocess.TimeoutExpired) as exc:
                return self.reply(503,json.dumps({'mode':'qnx','connected':False,'error':str(exc)}).encode())
        mapping={'/':('index.html','text/html; charset=utf-8'),'/index.html':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','text/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        if path not in mapping: return self.reply(404,b'Not found','text/plain')
        name,mime=mapping[path];self.reply(200,(WEB/name).read_bytes(),mime)
    def do_POST(self):
        if not self.valid_host(): return self.reply(403,b'{"error":"Local host required"}')
        try:
            # Local UI only; reject cross-site browser requests.
            if self.headers.get('Origin') not in (None, 'http://'+self.headers.get('Host','')): raise ValueError('Cross-origin request denied')
            size=int(self.headers.get('Content-Length','0'));number(size,1,65536)
            payload=json.loads(self.rfile.read(size));
            with tempfile.TemporaryDirectory() as temp:
                if self.path=='/api/verify-trace':
                    result,_,_=compile_request(payload,Path(temp));result=verify_trace(result['scenario_text'],result['selected'],payload['trace'])
                elif self.path=='/api/atlas':
                    f=Path(temp)/'atlas.txt';f.write_text(serialize(payload['scenario']));result=json.loads(command('atlas',f));result['platform']='qnx' if BRIDGE else 'host'
                elif self.path=='/api/benchmark': result=json.loads(command('benchmark',number(payload.get('count',3000),1,20000),42))
                elif self.path in ('/api/compile','/api/run'):
                    result,scenario,policy=compile_request(payload,Path(temp))
                    if self.path=='/api/run':
                        if not result['selected']['feasible']: raise ValueError('No verified policy to execute')
                        tick=number(payload.get('tick_ms',80),20,250); args=['run',scenario,policy,tick]
                        if payload.get('stress'):args.append('stress')
                        result['trace']=[json.loads(line) for line in command(*args).splitlines() if line.strip()]
                        result['trace_check']=verify_trace(result['scenario_text'],result['selected'],result['trace'])
                        if BRIDGE and result['trace'][-1].get('platform')!='qnx-native-pulse': raise ValueError('Target did not report QNX native execution')
                else:return self.reply(404,b'{"error":"Not found"}')
            self.reply(200,json.dumps(result).encode())
        except (ValueError,KeyError,TypeError,subprocess.TimeoutExpired,OSError) as exc:self.reply(400,json.dumps({'error':str(exc)}).encode())

def main():
    global BRIDGE
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);parser.add_argument('--qnx-key',help='SSH private key path for QNX VM on localhost:2222');args=parser.parse_args()
    if args.qnx_key:
        BRIDGE=QnxBridge(args.qnx_key)
        try: print('Connected target: '+BRIDGE.status(),flush=True)
        except (ValueError,OSError,subprocess.TimeoutExpired) as exc: raise SystemExit('QNX connection failed: '+str(exc))
    elif not BIN.is_file(): raise SystemExit('Run make first (Linux/WSL host), or use --qnx-key on Windows.')
    server=ThreadingHTTPServer(('127.0.0.1',args.port),Handler);print(f'MOIRAI: http://127.0.0.1:{args.port}',flush=True);server.serve_forever()
if __name__=='__main__':main()
