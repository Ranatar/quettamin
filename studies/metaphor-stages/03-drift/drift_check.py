"""Check drift batch outputs: completeness, field validity, calibration (class match >= 7/10). Prints per-batch status."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, sys
from pathlib import Path
from drift_agree import load, cls
D = DRIFT
REL = {'same', 'ref', 'spec', 'gen', 'mtn', 'mph', 'opp', 'repl', 'e'}
GROUPS = set('PW MK AN BP FD CA DF AV PA MO PT SR QN TM SP EM MT LM SO WH LJ RB GR'.split())
def check(b):
    S = json.load(open(D / 'slots.json'))[b]; f = D / 'out' / f'{b}.tsv'
    if not f.exists(): return 'нет файла', None
    A = load(f); R = load(D / 'ann_test_ref.tsv'); need = set(S['new']) | set(S['cal'])
    miss = need - set(A); bad = [c for c in need & set(A) if A[c][1] not in REL or A[c][2] not in {'0', '1', '2', '3', '-'}
                                 or (A[c][3] not in GROUPS | {'-'}) or (A[c][4] not in GROUPS | {'-'})]
    cal = sum(cls(A[c]) == cls(R[c]) for c in S['cal'] if c in A)
    ok = not miss and len(bad) <= 2 and cal >= 7
    return ('OK' if ok else 'ПЛОХО') + f' пропуск {len(miss)} брак {len(bad)} калибр {cal}/10', ok
if __name__ == '__main__':
    for b in sorted(json.load(open(D / 'slots.json'))): print(b, check(b)[0])
