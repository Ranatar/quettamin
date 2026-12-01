import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
from collections import Counter
from pathlib import Path
DATA = SAMPLE_DATA
ROOT = REPO
def load(f): return {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(f) if l.strip()}
A = load(DATA / 'ann.tsv'); B = load(DATA / 'ann_agent.tsv')
ks = [k for k in B if k in A]
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe)
def bin_(x): return 'x' if x == 'x' else ('0' if x == '0' else '1+')
MAC = lambda m: {'mph-s': 'mph', 'mph-q': 'mph', 'mph-f': 'mph'}.get(m, m)
for name, f in [('leap 0–3', lambda r: r[1]), ('сдвиг есть/нет', lambda r: bin_(r[1])), ('механизм', lambda r: r[2]),
                ('механизм (метафоры вместе)', lambda r: MAC(r[2])), ('цель tgt', lambda r: r[4]), ('источник src', lambda r: r[3]), ('параллель', lambda r: r[5])]:
    po, k = kappa([f(A[x]) for x in ks], [f(B[x]) for x in ks]); print(f'{name:28} согласие {100*po:.0f}%  каппа {k:.2f}')
sh = [x for x in ks if A[x][1] not in '0x' and B[x][1] not in '0x']
po, k = kappa([MAC(A[x][2]) for x in sh], [MAC(B[x][2]) for x in sh]); print('механизм там, где оба видят сдвиг', len(sh), f'{100*po:.0f}% каппа {k:.2f}')
for x in ks:
    if bin_(A[x][1]) != bin_(B[x][1]) or MAC(A[x][2]) != MAC(B[x][2]): print(' ', x, A[x][1:], B[x][1:])
