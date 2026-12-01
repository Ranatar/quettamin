"""Check census outputs: format, completeness, and the hidden reference cards (shift yes/no against 01-sample/data/ann_v2.tsv).
Prints one line per batch; a batch is FAIL when malformed, incomplete or below 7 of 10 on the reference cards."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, sys
from pathlib import Path
C = CENSUS
from schemes import LEAP, MECH, GROUPS
slots = json.load(open(C / 'slots.json'))
ref = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(SAMPLE_DATA / 'ann_v2.tsv')}
sh = lambda x: 'e' if x == 'e' else ('0' if x == '0' else '1+')
def check(b):
    f = C / 'out' / f'b{b:03d}.tsv'
    want = {k for k, v in slots.items() if v['batch'] == b}
    if not f.exists(): return 'MISSING', None
    rows = [l.rstrip('\n').split('\t') for l in open(f) if l.strip()]
    bad = [r for r in rows if len(r) < 7 or r[1] not in LEAP or r[2] not in MECH or r[3] not in GROUPS or r[4] not in GROUPS]
    got = {r[0] for r in rows}
    if bad or got != want: return f'FAIL format bad={len(bad)} missing={len(want - got)} extra={len(got - want)}', None
    hit = [sh(r[1]) == sh(ref[slots[r[0]]['ref']][1]) for r in rows if slots[r[0]]['ref']]
    ok = sum(hit)
    return ('OK' if ok >= 7 else 'FAIL calib'), ok
if __name__ == '__main__':
    bs = [int(x) for x in sys.argv[1:]] or range(1, 125)
    for b in bs:
        st, ok = check(b); print(f'b{b:03d} {st} calib={ok}')
