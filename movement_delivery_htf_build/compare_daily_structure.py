"""Compare the existing daily swing-sequence evidence with the research.
Uses existing turning_levels from the archived AutoBot diagnostic source and
its approved 3/3, 110-pip, 6-candle D1 rule. This is a recognition diagnostic,
not a proposal to use any new threshold or to treat mixed as range.
Run: python compare_daily_structure.py C3_INPUT AUTOBOT_DIAGNOSTIC_SOURCE
"""
import sys,json
from collections import Counter
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace
from validate_history import rows,aggregate
sys.path.insert(0, str(Path(sys.argv[2]).resolve()))
from levels.rules import turning_levels

def evidence(bars):
    move=D(110)
    cs=[SimpleNamespace(start=b["end"],sell_high=b["high"],sell_low=b["low"]) for b in bars]
    swings=turning_levels(cs,"sell",cs[0].start,3,move,6,lambda c,which:"")
    ix={b["end"]:i for i,b in enumerate(bars)}
    out=[]
    for lv in swings:
        side="high" if lv.type=="turning_high" else "low"
        i=ix[lv.candle_utc];v=lv.price
        j=next(k for k in range(i+1,min(len(bars),i+7)) if (bars[k]["low"]<=v-move if side=="high" else bars[k]["high"]>=v+move))
        out.append((max(i+3,j),i,side,v))
    return sorted(out)

def sequences(bars,known):
    c=Counter(); swings={"high":{},"low":{}}
    j=0
    for i in range(len(bars)):
        while j<len(known) and known[j][0]<=i:
            _,formation,side,price=known[j];swings[side][formation]=price;j+=1
        high=[x[1] for x in sorted(swings["high"].items())[-2:]]
        low=[x[1] for x in sorted(swings["low"].items())[-2:]]
        seq="unknown"
        if len(high)==len(low)==2:
            seq="up" if high[1]>high[0] and low[1]>low[0] else "down" if high[1]<high[0] and low[1]<low[0] else "mixed"
        c[seq]+=1
    return dict(c)

result={}
for block in ("development","later","november_mid"):
    _,h4=rows(block); bars=aggregate(h4,"1d")
    known=evidence(bars)
    # Prefix verification that recognition only uses then-known levels.
    for n in (len(bars)//2,len(bars)-1):
        assert evidence(bars[:n])==[x for x in known if x[0]<n]
    result[block]=dict(bars=len(bars),swing_count=len(known),sequence_counts=sequences(bars,known),prefix_checks=2)
Path(__file__).with_name("validation").joinpath("existing_daily_sequence.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps(result,indent=2))
