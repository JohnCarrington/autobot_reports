"""Events on the archived broker ticks, per contiguous segment (manifest 3e51faf, same day set as 5578b2a)."""
import sys, json
sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222')
import numpy as np
from run_archive import segments, ticks
from events import run
part, nparts, year, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
segs = [g for g in segments() if g[0]["date"].startswith(year)]
allev = []
for k, seg in enumerate(segs):
    if k % nparts != part: continue
    S, B, A = [], [], []
    for r in seg:
        s, b, a = ticks(r); S += s.tolist(); B += b.tolist(); A += a.tolist()
    o = np.argsort(np.array(S), kind="stable"); S = [S[i] for i in o]; B = [B[i] for i in o]; A = [A[i] for i in o]
    ev, _ = run(S, B, A); allev += ev
json.dump(allev, open(outp, "w"), default=str); print(year, part, len(allev))
