"""Homonym census: build batches / check / merge, as drift_near.py.
  build -> 06-homonyms/batches, slots.json (rest after my 60, 20% twice, 10 hidden calibration of my H0026–H0060)
  check -> fields, completeness, calibration (hom / related / e vs mine, >= 7/10)
  merge -> agreement.txt, adjudicate.json (rel class or bright differ), merged.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, sys
from pathlib import Path
from stats import kappa
H = HOM
REL = {'one', 'poly', 'hom', 'e'}; LINK = {'der', 'mtn', 'mph', 'spec', 'gen', 'opp', '-'}
GROUPS = set('PW MK AN BP FD CA DF AV PA MO PT SR QN TM SP EM MT LM SO WH LJ RB GR'.split()) | {'-'}
def load(f): return {l.split('\t')[0]: (l.rstrip('\n').split('\t') + [''] * 8)[:8] for l in open(f) if l.strip()}
cl = lambda r: 'hom' if r[1] == 'hom' else 'e' if r[1] == 'e' else 'rel'
def build():
    rnd = random.Random(20261201_1120); items = json.load(open(H / 'items.json')); text = {i['card']: i['text'] for i in items}
    ref = [l.split('\t')[0] for l in open(H / 'ann_ref.tsv')]; cal_pool = ref[25:]
    rest = [c for c in text if c not in ref]; rnd.shuffle(rest)
    dbl = sorted(rnd.sample(rest, round(0.2 * len(rest)))); nb = -(-len(rest) * 6 // 5 // 90); B = [[] for _ in range(nb)]
    for k, c in enumerate(rest): B[k % nb].append(c)
    for k, c in enumerate(dbl): B[(rest.index(c) % nb + 1 + k % (nb - 1)) % nb].append(c)
    (H / 'batches').mkdir(exist_ok=True); (H / 'out').mkdir(exist_ok=True); slots = {}
    for b, cs in enumerate(B, 1):
        assert len(set(cs)) == len(cs)
        cal = rnd.sample(cal_pool, 10); allc = cs + cal; rnd.shuffle(allc)
        (H / 'batches' / f'b{b:02d}.txt').write_text('\n'.join(text[c] for c in allc) + '\n'); slots[f'b{b:02d}'] = {'new': cs, 'cal': cal}
    json.dump(slots, open(H / 'slots.json', 'w')); print(nb, 'партий,', len(rest), 'карточек,', len(dbl), 'двойных')
def check():
    S = json.load(open(H / 'slots.json')); R = load(H / 'ann_ref.tsv')
    for b, s in S.items():
        f = H / 'out' / f'{b}.tsv'
        if not f.exists(): print(b, 'нет файла'); continue
        A = load(f); need = set(s['new']) | set(s['cal']); miss = need - set(A)
        bad = [c for c in need & set(A) if A[c][1] not in REL or A[c][2] not in LINK or A[c][3] not in GROUPS or A[c][4] not in GROUPS or A[c][5] not in {'y', 'n', '-'}]
        cal = sum(cl(A[c]) == cl(R[c]) for c in s['cal'] if c in A)
        print(b, 'OK' if not miss and len(bad) <= 2 and cal >= 7 else 'ПЛОХО', 'пропуск', len(miss), 'брак', len(bad), f'калибр {cal}/10')
def merge():
    S = json.load(open(H / 'slots.json')); got = {}
    for b, s in S.items():
        A = load(H / 'out' / f'{b}.tsv')
        for c in s['new']: got.setdefault(c, []).append(A[c])
    dbl = {c: v for c, v in got.items() if len(v) == 2}; out = []
    for name, f in [('класс', cl), ('rel', lambda r: r[1]), ('link', lambda r: r[2]), ('bright', lambda r: r[5])]:
        po, k = kappa([f(v[0]) for v in dbl.values()], [f(v[1]) for v in dbl.values()]); out.append(f'{name:6} {100*po:4.1f}%  κ {k:.2f}  (n={len(dbl)})')
    adj = {c: v for c, v in dbl.items() if cl(v[0]) != cl(v[1]) or (v[0][5] == 'y') != (v[1][5] == 'y')}
    json.dump({c: v[0] for c, v in got.items() if c not in adj}, open(H / 'merged.json', 'w'), ensure_ascii=False)
    json.dump(adj, open(H / 'adjudicate.json', 'w'), ensure_ascii=False)
    out.append(f'итого {len(got)}, к сверке {len(adj)}'); (H / 'agreement.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
if __name__ == '__main__': {'build': build, 'check': check, 'merge': merge}[sys.argv[1]]()
