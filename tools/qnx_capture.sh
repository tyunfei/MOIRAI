#!/usr/bin/env bash
# Run from an SDK-enabled host with SSH access to YOUR licensed QNX 8 target.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# != 1 || ! "$1" =~ ^[a-zA-Z0-9_.-]+@[a-zA-Z0-9_.-]+$ ]]; then
  echo 'Usage: tools/qnx_capture.sh USER@TARGET_HOST_OR_IPV4' >&2; exit 2
fi
TARGET=$1
command -v q++ >/dev/null || { echo 'Source your installed QNX SDP 8.0 environment first.' >&2; exit 2; }
mkdir -p evidence/qnx
make all
make qnx
q++ -V > evidence/qnx/toolchain.txt 2>&1 || true
build/moirai plan scenarios/balanced.txt evidence/qnx/balanced.policy > evidence/qnx/plan.json
REMOTE="/tmp/moirai-demo-$$"
ssh "$TARGET" "mkdir -p $REMOTE"
scp build/qnx/moirai scenarios/balanced.txt evidence/qnx/balanced.policy "$TARGET:$REMOTE/"
ssh "$TARGET" "uname -a; uname -m" > evidence/qnx/target.txt
ssh "$TARGET" "cd $REMOTE && chmod +x moirai && ./moirai verify balanced.txt balanced.policy" > evidence/qnx/verification.json
ssh "$TARGET" "cd $REMOTE && ./moirai run balanced.txt balanced.policy 80" > evidence/qnx/trace.jsonl
ssh "$TARGET" "cd $REMOTE && ./moirai run balanced.txt balanced.policy 80 stress" > evidence/qnx/stress-trace.jsonl
ssh "$TARGET" "cd $REMOTE && ./moirai benchmark 3000 42" > evidence/qnx/benchmark.json
python3 - <<'PY'
import json,sys
from pathlib import Path
sys.path.insert(0,'tools')
from verify_trace import verify_trace
root=Path('evidence/qnx'); scenario=Path('scenarios/balanced.txt').read_text();plan=json.loads((root/'plan.json').read_text())
for name in ('trace.jsonl','stress-trace.jsonl'):
    trace=[json.loads(x) for x in (root/name).read_text().splitlines()]; assert trace[-1]['platform']=='qnx-native-pulse','not a QNX trace';result=verify_trace(scenario,plan,trace);print(name,result);assert result['valid']
PY
printf '\nTarget evidence recorded in evidence/qnx/. Import trace.jsonl into the Balanced production dashboard.\n'
