import sys, datetime as dt
sys.argv=['x']; exec(open('run_live.py').read().split("out = {}")[0])
U=dt.timezone.utc; f=lambda t: dt.datetime.fromtimestamp(t,U).strftime('%d %H:%M')
for c in configs():
    if c['name'] in ('H1all C1/X100','H1all C3/X200','M1+H1 C1/X200','M1+H1 C3/X100','M1+M5 C1/X200'):
        print('==',c['name'])
        for t in run(P,c): print(f"  {'BUY' if t['side']>0 else 'SELL'} {f(t['t0'])} {t['p0']:.1f} -> {f(t['t1'])} {t['p1']:.1f} {t['pips']:+.1f} MAE {t['mae']:+.1f} {t['why1']}")
