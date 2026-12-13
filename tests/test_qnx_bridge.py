"""Exercise bridge orchestration using a local transport substitute, not QNX."""
import json, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from qnx_bridge import QnxBridge
from verify_trace import verify_trace
import serve

class LocalTransport(QnxBridge):
    def __init__(self, root):
        self.target='qnxuser@127.0.0.1';self.binary=str(ROOT/'build/moirai');self.root=str(root)
    def translate(self, s): return str(s).replace('/tmp/moirai/',self.root+'/')
    def ssh(self, script, allowed=(0,)):
        return self._exec(['sh','-c',self.translate(script)],allowed)
    def scp(self, src, dest):
        def path(s):return self.translate(str(s).removeprefix(self.target+':'))
        shutil.copyfile(path(src),path(dest))

class BridgeTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); remote=root/'remote';remote.mkdir(); bridge=LocalTransport(remote)
            s=ROOT/'scenarios/balanced.txt'; p=root/'policy.txt'
            plan=json.loads(bridge.command('plan',s,p));self.assertTrue(plan['verified']);self.assertEqual(plan['value'],160)
            self.assertTrue(json.loads(bridge.command('verify',s,p))['valid'])
            trace=[json.loads(x) for x in bridge.command('run',s,p,80).splitlines()]
            self.assertTrue(verify_trace(s.read_text(),plan,trace)['valid']);self.assertEqual(trace[-1]['platform'],'posix-host')
            self.assertEqual(json.loads(bridge.command('benchmark',3000,42))['exact_utility'],273749)
            profiles=[ROOT/'scenarios'/f'{n}.txt' for n in ('balanced','delayed','buffer_loss')]
            self.assertEqual(json.loads(bridge.command('robust',*profiles))['value'],90)
            self.assertEqual(len(json.loads(bridge.command('atlas',s))['cells']),63)
            self.assertEqual(list(remote.iterdir()),[])
    def test_invalid_command(self):
        bridge=LocalTransport('/tmp')
        for args in [('unknown',),('benchmark','1;echo bad',42),('run','a','b','80;bad'),('run','a','b',80,'other')]:
            with self.assertRaises(ValueError):bridge.command(*args)
