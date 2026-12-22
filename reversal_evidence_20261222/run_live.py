import sys, json, csv
sys.path.insert(0, '/home/autobot/research/dominant_moves_20261222')
from events import run
S, B, A = [], [], []
for d in sys.argv[1:]:
    for t, b, a in csv.reader(open(f'/home/autobot/research/dominant_moves_20261222/data/ticks/{d}.csv')):
        S.append(int(t) / 1000); B.append(float(b)); A.append(float(a))
ev, legs = run(S, B, A)
json.dump(ev, open('out/live_events.json', 'w'), default=str)
