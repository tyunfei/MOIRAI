#!/usr/bin/env python3
"""Extract a dashboard-exported scenario and exact policy for target transfer."""
import argparse,json,subprocess
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('certificate');p.add_argument('destination');a=p.parse_args();c=json.loads(Path(a.certificate).read_text());d=Path(a.destination);d.mkdir(parents=True,exist_ok=True)
s=d/'scenario.txt';policy=d/'policy.txt'
if s.exists() or policy.exists():raise SystemExit('Destination already contains scenario.txt or policy.txt; choose a new directory.')
s.write_text(c['scenario']);policy.write_text(c['policy']);root=Path(__file__).resolve().parents[1];r=subprocess.run([str(root/'build/moirai'),'verify',str(s),str(policy)],check=False);raise SystemExit(r.returncode)
