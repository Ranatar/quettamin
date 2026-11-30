"""Agreement on scheme D: agents A, B against the reference and each other (drift/ann_test_*.tsv)."""
import sys
from collections import Counter
from pathlib import Path
D = Path(__file__).resolve().parent / 'drift'
def load(f): return {l.split('\t')[0]: (l.rstrip('\n').split('\t') + [''] * 8)[:8] for l in open(f) if l.strip()}
def cls(r):  # none / shift / repl / e
    if r[1] in ('e',): return 'e'
    if r[1] == 'repl': return 'repl'
    return 'none' if r[2] in ('0', '-') else 'shift'
REL = lambda r: r[1] if cls(r) == 'shift' else cls(r)
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0
def compare(X, Y, nx, ny):
    ks = sorted(set(X) & set(Y)); print(f'== {nx} против {ny}, {len(ks)}')
    for name, f in [('класс (нет/сдвиг/замена/e)', cls), ('связь', REL), ('dist', lambda r: r[2]), ('куда', lambda r: r[4])]:
        po, k = kappa([f(X[c]) for c in ks], [f(Y[c]) for c in ks]); print(f'   {name:28} {100*po:3.0f}%  κ {k:.2f}')
if __name__ == '__main__':
    A = load(D / sys.argv[1]); B = load(D / sys.argv[2]); R = load(D / 'ann_test_ref.tsv')
    compare(A, R, 'A', 'эталон'); compare(B, R, 'B', 'эталон'); compare(A, B, 'A', 'B')
    if len(sys.argv) > 3:
        for c in sorted(R):
            if len({REL(R[c]), REL(A[c]), REL(B[c])}) > 1: print(c, 'эт', R[c][1:3], 'A', A[c][1:3], A[c][7], '| B', B[c][1:3], B[c][7])
