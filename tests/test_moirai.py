import itertools,json,random,subprocess,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; BIN=ROOT/'build/moirai'

def call(*args, code=0):
 p=subprocess.run([str(BIN),*map(str,args)],capture_output=True,text=True,timeout=20)
 if p.returncode!=code: raise AssertionError(f'{p.returncode} != {code}: {p.stderr} {p.stdout}')
 return p.stdout

def oracle(jobs,slots,available,delay):
 # Independent time-indexed exhaustive enumeration of every admissible
 # start and buffer choice; no transfer-order/earliest-start assumption.
 best=-1
 def search(i,occupied,robot,value):
  nonlocal best
  if i==len(jobs):best=max(best,value);return
  ready,deadline,duration,mask,utility,mandatory=jobs[i];duration+=delay
  if not mandatory:search(i+1,occupied,robot,value)
  for slot in range(slots):
   if not (mask&available&~occupied&(1<<slot)):continue
   for start in range(ready+1,deadline-duration-1):
    # Include trailing guard in robot reservation.
    used=((1<<(duration+1))-1)<<start
    if not robot&used:search(i+1,occupied|(1<<slot),robot|used,value+utility)
 search(0,0,0,0);return best

class Tests(unittest.TestCase):
 def plan(self,name,folder):
  s=ROOT/'scenarios'/f'{name}.txt';p=Path(folder)/'plan.txt';return json.loads(call('plan',s,p)),s,p
 def test_deadline_admission(self):
  with tempfile.TemporaryDirectory() as d:
   p,s,f=self.plan('default',d);self.assertTrue(p['verified']);self.assertEqual(p['admitted'],['WAFER_A']);self.assertEqual(p['deferred'],['WAFER_B']);self.assertTrue(json.loads(call('verify',s,f))['valid'])
 def test_balanced(self):
  with tempfile.TemporaryDirectory() as d:
   p,_,_=self.plan('balanced',d);self.assertEqual(p['value'],160);self.assertEqual(len(p['transfers']),2)
 def test_compatibility(self):
  with tempfile.TemporaryDirectory() as d:
   p,_,_=self.plan('compatibility',d);self.assertTrue(p['verified']);slots={t['job']:t['slot'] for t in p['transfers']};self.assertEqual(slots,{'WAFER_A':1,'WAFER_B':0})
 def test_impossible(self):
  with tempfile.TemporaryDirectory() as d:
   p,s,f=self.plan('blocked',d);self.assertFalse(p['feasible']);self.assertFalse(json.loads(call('verify',s,f,code=2))['valid']);call('run',s,f,80,code=1)
 def test_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   _,s,f=self.plan('balanced',d);original=f.read_text();lines=original.splitlines();a=lines[1].split();b=lines[2].split()
   mutations=[['PLAN1 1 999 2',*lines[1:]], [lines[0],lines[1],' '.join([b[0],a[1],b[2],b[3]])], [lines[0],lines[1],' '.join([b[0],b[1],a[2],str(int(a[2])+3)])], ['PLAN1 1 70 1',' '.join(b)],['PLAN1 1 160 2',lines[1],'99 1 5 8'],['PLAN1 1 160 2',lines[1],lines[1]]]
   for mutation in mutations:
    f.write_text('\n'.join(mutation)+'\n');self.assertFalse(json.loads(call('verify',s,f,code=2))['valid'])
 def test_oracle(self):
  rng=random.Random(740)
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'scenario.txt'
   for case in range(180):
    slots=2;available=rng.randrange(4);delay=rng.randrange(2);n=rng.randrange(1,5);jobs=[]
    for i in range(n):jobs.append((rng.randrange(3),rng.randrange(3,11),rng.randrange(1,4),rng.randrange(1,4),rng.randrange(1,20),rng.randrange(2)))
    f.write_text(f'MOIRAI1 {slots} {available} {delay} {n}\n'+''.join(f'W{i} '+ ' '.join(map(str,j))+'\n' for i,j in enumerate(jobs)));p=json.loads(call('plan',f));expected=oracle(jobs,slots,available,delay);self.assertEqual(p['value'] if p['feasible'] else -1,expected,msg=str(jobs))
 def test_robust(self):
  files=[ROOT/'scenarios'/f'{name}.txt' for name in ('balanced','delayed','buffer_loss')];r=json.loads(call('robust',*files));self.assertTrue(r['feasible']);self.assertEqual(r['admitted'],['WAFER_A']);self.assertTrue(all(p['verified'] and p['admitted']==r['admitted'] for p in r['profiles']))
 def test_runtime(self):
  with tempfile.TemporaryDirectory() as d:
   _,s,f=self.plan('balanced',d);r=[json.loads(x) for x in call('run',s,f,80).splitlines()];self.assertEqual(r[0]['event'],'COORDINATOR_KILLED');self.assertTrue(r[-1]['valid']);self.assertEqual(r[-1]['agents'],5);self.assertEqual(r[-1]['lease_mode'],'renewable-shared');self.assertGreaterEqual(r[-1]['heartbeats'],4);self.assertEqual(len({x['pid'] for x in r[:-1]}),6);self.assertEqual(sum(x.get('event')=='BUFFER_CAPTURE' for x in r),2)
 def test_atlas(self):
  s=ROOT/'scenarios/balanced.txt';r=json.loads(call('atlas',s));self.assertEqual(len(r['cells']),63)
  for c in r['cells']:
   self.assertEqual(c['feasible'],c['verified'])
   self.assertIn(c['value'],(0,90,160))
  self.assertTrue(any(c['verified'] for c in r['cells']));self.assertTrue(any(not c['verified'] for c in r['cells']))
 def test_benchmark(self):
  r=json.loads(call('benchmark',300,42));self.assertEqual(r['invariant_failures'],0);self.assertGreaterEqual(r['exact_utility'],r['greedy_utility'])
 def test_input_validation(self):
  with tempfile.TemporaryDirectory() as d:
   f=Path(d)/'bad';f.write_text('MOIRAI1 2 3 0 99\n');call('plan',f,code=1)
if __name__=='__main__':unittest.main()
