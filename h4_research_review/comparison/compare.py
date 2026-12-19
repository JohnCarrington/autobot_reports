"""Read-only comparison of causal swing references, no strategy or order replay."""
from pathlib import Path
import sys,csv,json,gzip,hashlib,statistics
from collections import defaultdict,Counter
from datetime import datetime,timedelta,timezone
from decimal import Decimal as D
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
C1=ROOT/'h4_research_review'/'GBPUSD_H4_C1_Recognition_Engine_v1_20261218'
HIER=ROOT/'h4_research_review'/'GBPUSD_H4_Williams_Swing_Hierarchy_20261218'
SRC=ROOT/'contextual_diagnostic_source'
sys.path[:0]=[str(SRC),str(HIER),str(C1)]
from prices.model import Candle,build_from
from levels.rules import turning_levels
from prices.calendar import Boundaries,MarketHours
from diagnose import cfg
from study import hierarchy
import pandas as pd
UTC=timezone.utc
def med(xs):return round(statistics.median(xs),3) if xs else None
def load_h4(block):
    with (C1/'fixtures'/f'{block}_h4.csv').open() as f:
        return [dict(end=datetime.fromisoformat(r['end']),open=D(r['open']),high=D(r['high']),low=D(r['low']),close=D(r['close']),count=int(r['bars'])) for r in csv.DictReader(f)]
def coarse(rows,kind):
    # Diagnostic UTC aggregation of H4, not IG UK time boundary parity.
    groups=defaultdict(list)
    for b in rows:
        t=b['end']-timedelta(microseconds=1)
        midnight=t.replace(hour=0,minute=0,second=0,microsecond=0)
        end=midnight+timedelta(days=1) if kind=='daily' else midnight-timedelta(days=(midnight.weekday()+1)%7)+timedelta(days=7)
        groups[end].append(b)
    return [dict(end=end,open=bs[0]['open'],high=max(b['high'] for b in bs),low=min(b['low'] for b in bs),close=bs[-1]['close'],count=sum(b['count'] for b in bs)) for end,bs in sorted(groups.items()) if end<=rows[-1]['end']]
def ladder(rows):
    df=pd.DataFrame(rows).set_index('end')
    # Use the actual supplied research implementation (mother-bar convention).
    p,retained=hierarchy(df,True)
    out={}
    for r in p.itertuples():
        key=(r.side,r.formation.to_pydatetime())
        out.setdefault(key,{})[r.level]=r.known.to_pydatetime()
    return out,retained
def baseline(rows,kind):
    # Exact rule from accessible AutoBot ancestor (3 each side, move within 6).
    # Archive rows in pips, so points_per_pip=1 for this comparison.
    move={'H4':D(40),'D1':D(110),'H1':D(20)}.get(kind)
    if move is None:return None
    # Legacy function needs only these attributes; represent completed candle ends as
    # identifiers rather than changing the rule. Map source known time as planner._known.
    from types import SimpleNamespace
    cs=[SimpleNamespace(start=b['end'],sell_high=b['high'],sell_low=b['low']) for b in rows]
    found=turning_levels(cs,'sell',cs[0].start,3,move,6,lambda c,which:'')
    ix={b['end']:i for i,b in enumerate(rows)}
    out={}
    for lv in found:
        side='high' if lv.type=='turning_high' else 'low'
        i=ix[lv.candle_utc];v=lv.price
        j=next(k for k in range(i+1,min(len(rows),i+7)) if (rows[k]['low']<=v-move if side=='high' else rows[k]['high']>=v+move))
        out[(side,lv.candle_utc)]=rows[max(i+3,j)]['end']
    return out
def stats(rows,kind,block,reference=None):
    w,kept=ladder(rows); a=baseline(rows,kind)
    def mins(t0,t1):return (t1-t0).total_seconds()/60
    # Compare output availability, never use a future rank at an earlier timestamp.
    z=dict(block=block,horizon=kind,bars=len(rows),retained=kept,start=rows[0]['end'].isoformat(),end=rows[-1]['end'].isoformat(),levels=[])
    pos={b['end']:i for i,b in enumerate(rows)}
    for level in (1,2,3):
        ws={k:v[level] for k,v in w.items() if level in v}
        t=dict(rank=level,count=len(ws),median_lag_minutes=med([mins(k[1],t) for k,t in ws.items()]),median_lag_observed_bars=med([pos[t]-pos[k[1]] for k,t in ws.items()]))
        if a is not None:
            shared=set(a)&set(ws);delta=[mins(ws[k],a[k]) for k in shared]
            t.update(shared=len(shared),only_williams=len(set(ws)-set(a)),only_baseline=len(set(a)-set(ws)),before=sum(x>0 for x in delta),same=sum(x==0 for x in delta),after=sum(x<0 for x in delta),median_lead_minutes=med(delta))
        if reference is not None:t['reference_matches']=len(set(ws)&set(reference))
        z['levels'].append(t)
    if a is not None:
        z['baseline_count']=len(a);z['baseline_median_lag_minutes']=med([mins(k[1],t) for k,t in a.items()]);z['baseline_median_lag_observed_bars']=med([pos[t]-pos[k[1]] for k,t in a.items()])
        if reference is not None:z['baseline_reference_matches']=len(set(a)&set(reference))
    if reference is not None:
        z['reference_count']=len(reference)
        z['reference_rows']=[dict(side=k[0],formation=k[1].isoformat(),baseline=a.get(k).isoformat() if a and k in a else None,**{f'W{n}':w[k][n].isoformat() if k in w and n in w[k] else None for n in (1,2,3)}) for k in reference]
    # Prefix availability checks: each promotion and existing swing known before cutoff matches full.
    for n in sorted({len(rows)//4,len(rows)//2,3*len(rows)//4,len(rows)-1}):
        if n<10:continue
        cut=rows[n-1]['end'];p,_=ladder(rows[:n])
        ex={k:{l:t for l,t in v.items() if t<=cut} for k,v in w.items()};ex={k:v for k,v in ex.items() if v}
        assert p==ex,(block,kind,'Williams prefix')
        if a is not None:assert baseline(rows[:n],kind)=={k:t for k,t in a.items() if t<=cut},(block,kind,'baseline prefix')
    # Exact identity and point-in-time ledger for reproduction.
    f=HERE/(block+'_'+kind+'_references.csv')
    with f.open('w',newline='') as fh:
        writer=csv.writer(fh);writer.writerow(['side','formation','price_pips','existing_known','W1_known','W2_known','W3_known'])
        for k in sorted(set(w)|(set(a) if a is not None else set()),key=lambda k:(k[1],k[0])):
            writer.writerow([*k,rows[pos[k[1]]][k[0]],a.get(k,'') if a is not None else '',*[w.get(k,{}).get(l,'') for l in (1,2,3)]])
    return z
def refs(block):
    with (C1/'fixtures'/f'{block}_reference.csv').open() as f:p=list(csv.DictReader(f))
    points=[('low' if r['direction']=='UP' else 'high',datetime.fromisoformat(r['start_h4_end_utc'])) for r in p]
    r=p[-1];points.append(('high' if r['direction']=='UP' else 'low',datetime.fromisoformat(r['end_h4_end_utc'])))
    return points
def ticks():
    s,scale=cfg();hours=MarketHours(s.market_hours);bounds=Boundaries(s.candles,hours)
    bars=[];ohi=None;cache={};total=0;last=None
    p=SRC/'manifest_subset.json'
    def emit():
        if ohi is not None:
            t,o,h,l,c=ohi
            bars.append(dict(end=t+timedelta(minutes=5),open=o,high=h,low=l,close=c,count=1))
    for m in json.loads(p.read_text()):
        f=(ROOT/('strategy_warm_archive' if m['date_naive']<'2026-01-05' else 'strategy_tick_diagnostic_data'))/m['gzip_file']
        assert hashlib.sha256(f.read_bytes()).hexdigest()==m['gzip_sha256']
        offset=timedelta(hours=5 if m['date_naive']<'2026-01-01' else 0);n=0
        with gzip.open(f,'rt') as fh:
            for r in csv.DictReader(fh):
                t=datetime.fromisoformat(r['timestamp']).replace(tzinfo=UTC)+offset
                assert last is None or t>=last
                last=t;n+=1
                b=t.replace(minute=t.minute//5*5,second=0,microsecond=0)
                if b not in cache:cache[b]=hours.is_open(b)
                if not cache[b]:continue
                v=D(r['bid'])*D(10000)
                if ohi is None or ohi[0]!=b:emit();ohi=[b,v,v,v,v]
                else:ohi[2]=max(ohi[2],v);ohi[3]=min(ohi[3],v);ohi[4]=v
        assert n==m['tick_count'];total+=n
    emit()
    # H1 exact archive bucket (UTC hour) and observed 5M component counts.
    groups=defaultdict(list)
    for b in bars:
        start=b['end']-timedelta(minutes=5)
        end=start.replace(minute=0,second=0,microsecond=0)+timedelta(hours=1)
        groups[end].append(b)
    hourly=[dict(end=end,open=rs[0]['open'],high=max(r['high'] for r in rs),low=min(r['low'] for r in rs),close=rs[-1]['close'],count=len(rs)) for end,rs in sorted(groups.items()) if end<=bars[-1]['end']]
    return bars,hourly,total
def main():
    out=[]
    for block in ('development','later'):
        h=load_h4(block)
        out.append(stats(h,'H4',block,refs(block)))
        for kind,label in [('daily','D1'),('weekly','W1w')]:
            out.append(stats(coarse(h,kind),label,block))
    print('H4/D1/weekly completed',flush=True)
    m,h,n=ticks();print('tick count',n,'M5',len(m),'H1',len(h),flush=True)
    out+=[stats(h,'H1','archived_ticks'),stats(m,'M5','archived_ticks')]
    (HERE/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
    for x in out:
        print(x['block'],x['horizon'],x['bars'],'baseline',x.get('baseline_count'),'rank stats',x['levels'],flush=True)
if __name__=='__main__':main()
