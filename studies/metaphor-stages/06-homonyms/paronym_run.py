"""Paronym census on 06-homonyms/paronyms_rules.json with scheme H, as hom_run.py: build / check / merge in
06-homonyms/paronyms/ (2 batches, 20% twice, 10 hidden calibration cards of my homonym reference each)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, sys
from pathlib import Path
from hom_run import load, cl, REL, LINK, GROUPS
from stats import kappa
H = HOM; P = H / 'paronyms'
def side(x): return f"«{x['gloss']}»" + (f" (от √«{x['rootgloss']}»)" if x['rootgloss'] else '')
def build():
    rnd = random.Random(20261201_1350); items = json.load(open(H / 'paronyms_rules.json')); rnd.shuffle(items)
    for k, p in enumerate(items, 1): p['card'] = f'P{k:03d}'; p['text'] = f"{p['card']} [слово ~ слово] {side(p['a'])} ~ {side(p['b'])}"
    P.mkdir(exist_ok=True); json.dump(items, open(P / 'items.json', 'w'), ensure_ascii=False)
    hitems = {i['card']: i['text'] for i in json.load(open(H / 'items.json'))}
    ref = [l.split('\t')[0] for l in open(H / 'ann_ref.tsv')][25:]
    cards = [p['card'] for p in items]; text = {p['card']: p['text'] for p in items} | hitems
    dbl = rnd.sample(cards, round(0.2 * len(cards))); B = [cards[0::2], cards[1::2]]
    for c in dbl: B[0 if c in B[1] else 1].append(c)
    (P / 'batches').mkdir(exist_ok=True); (P / 'out').mkdir(exist_ok=True); slots = {}
    for b, cs in enumerate(B, 1):
        cal = rnd.sample(ref, 10); allc = cs + cal; rnd.shuffle(allc)
        (P / 'batches' / f'b{b}.txt').write_text('\n'.join(text[c] for c in allc) + '\n'); slots[f'b{b}'] = {'new': cs, 'cal': cal}
    json.dump(slots, open(P / 'slots.json', 'w')); print(len(cards), [len(b) for b in B])
def check():
    S = json.load(open(P / 'slots.json')); R = load(H / 'ann_ref.tsv')
    for b, s in S.items():
        A = load(P / 'out' / f'{b}.tsv'); need = set(s['new']) | set(s['cal'])
        bad = [c for c in need & set(A) if A[c][1] not in REL or A[c][2] not in LINK or A[c][3] not in GROUPS or A[c][4] not in GROUPS]
        print(b, 'пропуск', len(need - set(A)), 'брак', len(bad), 'калибр', sum(cl(A[c]) == cl(R[c]) for c in s['cal']))
def merge():
    S = json.load(open(P / 'slots.json')); got = {}
    for b, s in S.items():
        A = load(P / 'out' / f'{b}.tsv')
        for c in s['new']: got.setdefault(c, []).append(A[c])
    dbl = {c: v for c, v in got.items() if len(v) == 2}
    for name, f in [('класс', cl), ('bright', lambda r: r[5])]:
        po, k = kappa([f(v[0]) for v in dbl.values()], [f(v[1]) for v in dbl.values()]); print(f'{name} {100*po:.0f}% κ {k:.2f} n={len(dbl)}')
    adj = {c: v for c, v in dbl.items() if cl(v[0]) != cl(v[1]) or (v[0][5] == 'y') != (v[1][5] == 'y')}
    json.dump({c: v[0] for c, v in got.items() if c not in adj}, open(P / 'merged.json', 'w'), ensure_ascii=False)
    json.dump(adj, open(P / 'adjudicate.json', 'w'), ensure_ascii=False); print('к сверке', len(adj))
if __name__ == '__main__': {'build': build, 'check': check, 'merge': merge}[sys.argv[1]]()
