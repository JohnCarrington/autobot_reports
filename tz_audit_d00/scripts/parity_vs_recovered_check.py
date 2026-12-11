"""Prove recovered_50.csv ≡ parity_50.csv after TZ normalisation.
Normalises parity sig_ns to physical real-UTC by subtracting (5 - true_shift_h)
hours, then checks the trade sets are identical on (strategy, date, side,
physical UTC signal instant, pips, reason)."""
import csv
from datetime import date, timedelta
from pathlib import Path

NS = 10**9
H  = 3600 * NS

def last_sun(y, m):
    d = date(y, m, 31)
    return d - timedelta(days=(d.weekday()+1) % 7)

def true_shift(file_date):
    d = date.fromisoformat(file_date)
    if d.year >= 2026: return 5
    return 4 if last_sun(d.year, 3) <= d < last_sun(d.year, 10) else 5

HERE = Path(__file__).resolve().parent.parent

def normalise_parity(r):
    sh = 5 - true_shift(r['date'])
    return (r['strategy'], r['date'], r['side'],
            int(r['sig_ns']) - sh * H, r['pips'], r['reason'])

def adj_key(r):
    return (r['strategy'], r['date'], r['side'],
            int(r['sig_ns']), r['pips'], r['reason'])

par = sorted(normalise_parity(r) for r in csv.DictReader(open(HERE/'results'/'parity_50.csv')))
adj = sorted(adj_key(r)          for r in csv.DictReader(open(HERE/'results'/'recovered_50.csv')))
print(f'parity (normalised to real-UTC) : {len(par)} trades')
print(f'recovered                         : {len(adj)} trades')
assert par == adj, 'parity ≠ recovered after TZ normalisation'
print('IDENTITY: parity ≡ recovered (byte-equal on strat/date/side/UTC-instant/pips/reason)')
