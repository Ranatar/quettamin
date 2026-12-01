"""Agreement on scheme v2: two fresh agents (A, B) on the same 100 cards against the reference (01-sample/data/ann_v2.tsv) and each other."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import sys
from collections import Counter
from pathlib import Path
DATA = SAMPLE_DATA
def load(f): return {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f) if l.strip()}
R = load(DATA / 'ann_v2.tsv')
A = load(DATA / 'ann_v2_agentA.tsv'); B = load(DATA / 'ann_v2_agentB.tsv')
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0
def shift(r): return 'e' if r[1] in ('e', 'x') else ('0' if r[1] == '0' else '1+')
def bold(r): return 'e' if r[1] in ('e', 'x') else ('2+' if r[1] in ('2', '3') else '<2')
MG = lambda r: 'mph' if r[2].startswith('mph') else r[2]
AXES = [('сдвиг есть/нет', shift), ('балл 0–3', lambda r: r[1]), ('смелый ≥2', bold), ('механизм', MG), ('куда', lambda r: r[4]), ('откуда', lambda r: r[3])]
for na, X, nb, Y in [('A', A, 'эталон', R), ('B', B, 'эталон', R), ('A', A, 'B', B)]:
    ks = sorted(k for k in X if k in Y)
    print(f'== {na} против {nb}, карточек {len(ks)}')
    for name, f in AXES:
        po, k = kappa([f(X[c]) for c in ks], [f(Y[c]) for c in ks]); print(f'   {name:16} {100*po:3.0f}%  κ {k:.2f}')
    both = [c for c in ks if shift(X[c]) == shift(Y[c]) == '1+']
    if both:
        po, k = kappa([MG(X[c]) for c in both], [MG(Y[c]) for c in both]); print(f'   механизм, где оба видят сдвиг ({len(both)}): {100*po:.0f}%  κ {k:.2f}')
if len(sys.argv) > 1:
    for c in sorted(A):
        if shift(A[c]) != shift(R[c]) or shift(B[c]) != shift(R[c]):
            print(c, 'эт', R[c][1:3], '| A', A[c][1:3], A[c][7] if len(A[c]) > 7 else '', '| B', B[c][1:3], B[c][7] if len(B[c]) > 7 else '')
