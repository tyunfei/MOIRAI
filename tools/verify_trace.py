#!/usr/bin/env python3
"""Independent checker for exported, untrusted runtime traces (no planner calls)."""
import argparse,json,math,sys
from pathlib import Path

def verify_trace(scenario, plan, trace):
    errors=[]
    def need(condition,message):
        if not condition: errors.append(message)
    try:
        lines=scenario.strip().splitlines(); head=lines[0].split();jobs={}
        for line in lines[1:]:
            id,ready,deadline,duration,mask,value,mandatory=line.split();jobs[id]={'deadline':int(deadline),'duration':int(duration)+int(head[3])}
        summaries=[x for x in trace if x.get('type')=='summary'];need(len(summaries)==1,'expected one summary');summary=summaries[0]
        events=[x for x in trace if x.get('type')=='event'];tick=summary['tick_ms'];need(type(tick) is int and 20<=tick<=1000,'invalid tick size');need(summary['platform'] in ('qnx-native-pulse','posix-host'),'unknown platform');need(summary['valid'] is True,'runtime reported failure');need(len(trace)==len(events)+1 and trace[-1].get('type')=='summary','unexpected record type/order')
        def signature(e,key):return (e['agent_id'],e['job'],e['slot'],e[key],e['event'])
        expected=sorted((signature(e,'tick') for e in plan['events']),key=str);normal=[e for e in events if e['event']!='COORDINATOR_KILLED'];actual=sorted((signature(e,'scheduled_tick') for e in normal),key=str);need(expected==actual,'event set differs from compiled policy')
        killed=[e for e in events if e['event']=='COORDINATOR_KILLED'];need(len(killed)==1 and events[0]==killed[0] and killed[0]['actual_ms']<0 and killed[0]['pid']==summary['coordinator_pid'],'coordinator termination record invalid')
        need(all(e['platform']==summary['platform'] and math.isfinite(e['actual_ms']) and type(e['pid']) is int and e['pid']>0 for e in events),'invalid event metadata');need(all(a['actual_ms']<=b['actual_ms'] for a,b in zip(events,events[1:])),'events not chronological')
        eps=.015 # exported decimal timestamps, not a physical safety tolerance
        per_agent={};latencies=[]
        for e in normal:
            agent=e['agent_id'];pid=e['pid'];per_agent.setdefault(agent,set()).add(pid);need(pid!=summary['coordinator_pid'],'coordinator emitted recovery event');late=e['actual_ms']-tick*e['scheduled_tick'];need(late>=-eps,'early event');need(abs(e['lateness_us']/1000-late)<=eps,'lateness inconsistent with timestamp');latencies.append(e['lateness_us'])
        need(all(len(p)==1 for p in per_agent.values()) and len(set.union(*per_agent.values()))==len(per_agent)==summary['agents'],'agents not independently identified');need(max(latencies,default=0)==summary['max_lateness_us'],'maximum lateness mismatch')
        lookup={(e['event'],e['job']):e['actual_ms'] for e in normal};last_end=-1
        for t in sorted(plan['transfers'],key=lambda t:t['start']):
            j=t['job'];start=lookup['TRANSFER_START',j];end=lookup['TRANSFER_END',j];capture=lookup['BUFFER_CAPTURE',j];prep=lookup['CHAMBER_READY',j];need(start+eps>=max(prep,lookup['FEED_CLOSED',None],lookup['BUFFER_ARMED',None],last_end),'prerequisite/robot overlap: '+j);need(end-start+eps>=jobs[j]['duration']*tick,'transfer duration: '+j);need(capture+eps>=end and capture<=jobs[j]['deadline']*tick+eps,'capture deadline/order: '+j);last_end=end
    except (KeyError,ValueError,IndexError,TypeError,AttributeError,OverflowError) as e: errors.append('malformed trace or policy: '+str(e))
    return {'valid':not errors,'errors':errors,'provenance':'unverified; structural and timing checks only'}

def main():
    p=argparse.ArgumentParser();p.add_argument('certificate');p.add_argument('trace',nargs='?');a=p.parse_args();c=json.loads(Path(a.certificate).read_text());trace=[json.loads(x) for x in Path(a.trace).read_text().splitlines()] if a.trace else c['trace'];r=verify_trace(c['scenario'],c['plan'],trace);print(json.dumps(r,indent=2));return 0 if r['valid'] else 1
if __name__=='__main__':sys.exit(main())
