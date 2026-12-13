#!/usr/bin/env python3
"""Compare two native scheduling modes, retaining all trials including failures."""
import argparse
import datetime
import json
import statistics
import subprocess
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--repeats', type=int, default=10)
    parser.add_argument('--key', default=r'C:\QNXWorkspace\moirai_vm_key')
    args = parser.parse_args()
    if not 1 <= args.repeats <= 50:
        parser.error('repeats must be 1..50')
    ssh = ['ssh', '-p', '2222', '-o', 'BatchMode=yes', '-o', 'IdentitiesOnly=yes', '-o', 'StrictHostKeyChecking=yes', '-o', 'MACs=hmac-sha2-256', '-o', 'ConnectTimeout=5', '-i', args.key, 'qnxuser@127.0.0.1']
    def execute(command):
        return subprocess.run(ssh + [command], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=40)
    target = execute('uname -a')
    if target.returncode != 0 or not target.stdout.startswith('QNX ') or ' 8.0.' not in target.stdout:
        raise SystemExit('Expected QNX 8.0: ' + target.stdout + target.stderr)
    folder = Path(__file__).resolve().parents[1] / 'evidence' / 'qnx-scheduling' / datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    folder.mkdir(parents=True, exist_ok=False)
    print('Evidence:', folder, flush=True)
    (folder/'target.txt').write_text(target.stdout, encoding='utf-8')
    rows = []
    for i in range(1, args.repeats+1):
        # Alternate order to reduce systematic warm-up or time-of-run bias.
        modes = [('equal', '1'), ('isolated', '0')]
        if i % 2 == 0:
            modes.reverse()
        for mode, env in modes:
            name = f'{mode}-{i:02d}'
            result = {'mode': mode, 'repeat': i, 'pass': False}
            try:
                p = execute(f'cd /tmp/moirai && MOIRAI_EQUAL_PRIORITY={env} ./moirai run balanced.smoke.txt balanced.smoke.policy 100 stress')
                (folder/(name+'.jsonl')).write_text(p.stdout, encoding='utf-8')
                (folder/(name+'.stderr.txt')).write_text(p.stderr, encoding='utf-8')
                trace = [json.loads(line) for line in p.stdout.splitlines() if line.strip()]
                summary = trace[-1] if trace else {}
                result.update(exit_code=p.returncode, summary=summary)
                expected = 'inherited' if mode == 'equal' else 'qnx-priority-isolation'
                correct_mode = summary.get('scheduling_mode') == expected and isinstance(summary.get('base_priority'), int) and summary.get('recovery_priority') == summary['base_priority'] + (mode == 'isolated')
                result['mode_confirmed'] = correct_mode
                result['pass'] = (p.returncode == 0 and correct_mode and summary.get('platform') == 'qnx-native-pulse' and summary.get('stress') is True and summary.get('tick_ms') == 100 and summary.get('valid') is True and not summary.get('errors') and sorted(e['job'] for e in trace if e.get('event') == 'BUFFER_CAPTURE') == ['WAFER_A','WAFER_B'])
                if not correct_mode:
                    result['diagnostic'] = 'Requested scheduling mode not confirmed; check deployment and stderr.'
            except (OSError, subprocess.TimeoutExpired, ValueError, KeyError, TypeError) as exc:
                result['diagnostic'] = str(exc)
                if isinstance(exc, subprocess.TimeoutExpired):
                    for suffix, data in [('jsonl', exc.stdout), ('stderr.txt', exc.stderr)]:
                        if data is not None:
                            (folder/(name+'.'+suffix)).write_bytes(data if isinstance(data,bytes) else data.encode('utf-8'))
            rows.append(result)
            (folder/'report.json').write_text(json.dumps(rows, indent=2)+'\n', encoding='utf-8')
            s = result.get('summary', {})
            print(f"{'PASS' if result['pass'] else 'FAIL'} {name} | max lateness={s.get('max_lateness_us','unknown')} us | {s.get('errors') or result.get('diagnostic','')}", flush=True)
    for mode in ('equal','isolated'):
        group = [r for r in rows if r['mode']==mode]
        latencies = [r['summary']['max_lateness_us'] for r in group if r['pass'] and 'max_lateness_us' in r.get('summary',{})]
        print(f"{mode}: {sum(r['pass'] for r in group)}/{len(group)} passed; median of successful run maxima: {statistics.median(latencies) if latencies else 'n/a'} us", flush=True)
    print('Evidence:', folder)
    return 0 if all(r['pass'] for r in rows if r['mode']=='isolated') else 1

if __name__ == '__main__':
    raise SystemExit(main())
