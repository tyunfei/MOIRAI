"""SSH transport to the locally forwarded QNX VM. No password storage or shell input from UI."""
import re
import subprocess
import uuid
from pathlib import Path

class QnxBridge:
    def __init__(self, identity):
        self.target = 'qnxuser@127.0.0.1'
        self.options = ['-o','BatchMode=yes','-o','IdentitiesOnly=yes','-o','StrictHostKeyChecking=yes','-o','MACs=hmac-sha2-256','-o','ConnectTimeout=5','-i',str(Path(identity).resolve())]
        self.binary = '/tmp/moirai/moirai'

    def _exec(self, args, allowed=(0,), timeout=40):
        p = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
        if p.returncode not in allowed:
            raise ValueError((p.stderr or p.stdout or f'Command failed ({p.returncode})').strip())
        return p.stdout

    def ssh(self, script, allowed=(0,)):
        return self._exec(['ssh','-p','2222',*self.options,self.target,script],allowed)

    def scp(self, source, destination):
        return self._exec(['scp','-P','2222',*self.options,str(source),str(destination)])

    def status(self):
        target = self.ssh('uname -a && test -x /tmp/moirai/moirai').strip()
        if not target.startswith('QNX ') or ' 8.0.' not in target:
            raise ValueError('Expected a QNX 8.0 target, got '+target)
        return target

    def command(self, *args):
        action = args[0]
        if action == 'benchmark':
            if len(args)!=3 or not all(re.fullmatch(r'[0-9]+',str(v)) for v in args[1:]): raise ValueError('Invalid benchmark arguments')
            return self.ssh(f'{self.binary} benchmark {args[1]} {args[2]}')
        if action not in ('plan','verify','run','robust','atlas'): raise ValueError('Unsupported target operation')
        if (action=='atlas' and len(args)!=2) or (action in ('plan','verify') and len(args)!=3) or (action=='run' and len(args) not in (4,5)) or (action=='robust' and not 3<=len(args)<=9): raise ValueError('Invalid command shape')
        if action=='run' and (not re.fullmatch(r'[0-9]+',str(args[3])) or (len(args)==5 and args[4]!='stress')): raise ValueError('Invalid execution options')
        remote='/tmp/moirai/ui_'+uuid.uuid4().hex
        self.ssh('mkdir -m 700 '+remote)
        try:
            files = args[1:] if action=='robust' else args[1:3]
            names=[]
            for i,path in enumerate(files):
                name=f'input{i}.txt';names.append(name)
                if action=='plan' and i==1: continue
                self.scp(Path(path).resolve(),self.target+':'+remote+'/'+name)
            tail = ' '.join(map(str,args[3:])) if action=='run' else ''
            out=self.ssh(f'cd {remote} && {self.binary} {action} '+ ' '.join(names)+' '+tail, (0,5) if action=='run' else (0,))
            if action=='plan': self.scp(self.target+':'+remote+'/'+names[1],Path(args[2]).resolve())
            return out
        finally:
            try: self.ssh('rm -rf '+remote)
            except (ValueError,OSError,subprocess.TimeoutExpired): pass
