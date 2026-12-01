"""Merge drift batch outputs: doubles -> agreement (κ), disagreements on relation -> 03-drift/adjudicate.json;
singles, pilot and test reference -> 03-drift/merged.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from pathlib import Path
from drift_agree import load, cls, REL, kappa
D = DRIFT
if __name__ == '__main__':
    S = json.load(open(D / 'slots.json')); got = {}
    for b, s in S.items():
        A = load(D / 'out' / f'{b}.tsv')
        for c in s['new']: got.setdefault(c, []).append(A[c])
    for f in ('ann_pilot.tsv', 'ann_test_ref.tsv'):
        for c, r in load(D / f).items(): got[c] = [r]
    dbl = {c: v for c, v in got.items() if len(v) == 2}
    out = []
    for name, f in [('класс', cls), ('связь', REL), ('dist', lambda r: r[2]), ('куда', lambda r: r[4])]:
        po, k = kappa([f(v[0]) for v in dbl.values()], [f(v[1]) for v in dbl.values()])
        out.append(f'{name:8} {100*po:4.1f}%  κ {k:.2f}  (n={len(dbl)})')
    adj = {c: v for c, v in dbl.items() if REL(v[0]) != REL(v[1]) or (cls(v[0]) == 'shift' and v[0][2] != v[1][2])}
    merged = {c: v[0] for c, v in got.items() if c not in adj}
    json.dump(merged, open(D / 'merged.json', 'w'), ensure_ascii=False)
    json.dump(adj, open(D / 'adjudicate.json', 'w'), ensure_ascii=False)
    out.append(f'итого {len(got)}, к сверке {len(adj)}'); (D / 'agreement.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
