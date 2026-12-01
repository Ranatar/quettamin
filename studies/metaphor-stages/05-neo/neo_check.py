"""Check neo batch outputs: format, completeness, hidden reference cards (shift yes/no vs 01-sample/data/ann_v2.tsv, ≥7/10),
and the bridge cards against the census (reported, not a gate)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, sys
from pathlib import Path
from schemes import LEAP, MECH, GROUPS
N = NEO
slots = json.load(open(N / 'slots.json'))
ref = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(SAMPLE_DATA / 'ann_v2.tsv')}
final = {i['id']: i for i in json.load(open(CENSUS / 'final.json'))}
sh = lambda x: 'e' if x == 'e' else ('0' if x == '0' else '1+')
def rows(b):
    f = N / 'out' / f'b{b:02d}.tsv'
    return [l.rstrip('\n').split('\t') for l in open(f) if l.strip()] if f.exists() else None
def check(b):
    R = rows(b); want = {k for k, v in slots.items() if v['batch'] == b}
    if R is None: return 'MISSING', None, None
    bad = [r for r in R if len(r) < 7 or r[1] not in LEAP or r[2] not in MECH or r[3] not in GROUPS or r[4] not in GROUPS]
    got = {r[0] for r in R}
    if len(bad) > 2 or got != want: return f'FAIL bad={len(bad)} missing={len(want - got)} extra={len(got - want)}', None, None
    cal = sum(sh(r[1]) == sh(ref[slots[r[0]]['ref']][1]) for r in R if slots[r[0]]['role'] == 'ref')
    br = sum(sh(r[1]) == sh(final[slots[r[0]]['id']]['leap']) for r in R if slots[r[0]]['role'] == 'bridge')
    return ('OK' if cal >= 7 else 'FAIL calib'), cal, br
if __name__ == '__main__':
    nb = max(v['batch'] for v in slots.values())
    for b in ([int(x) for x in sys.argv[1:]] or range(1, nb + 1)):
        st, cal, br = check(b)
        if st != 'MISSING': print(f'b{b:02d} {st} calib={cal} bridge={br}')
