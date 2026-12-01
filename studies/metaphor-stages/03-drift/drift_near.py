"""The rest of the near pairs (glosses sharing a content word), so that the drift census needs no sample weights.
  python3 drift_near.py build  -> 03-drift/near/items.json (D2033…), batches/bNN.txt, slots.json
  python3 drift_near.py check  -> completeness, fields, calibration (class vs 03-drift/ann_test_ref.tsv, ≥7/10)
  python3 drift_near.py merge  -> agreement.txt, adjudicate.json, merged.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, sys
from pathlib import Path
from drift_agree import load, cls, REL, kappa
D = DRIFT; N = D / 'near'
CLASS = {'masc-name': 'человек', 'fem-name': 'человек', 'place-name': 'место', 'collective-name': 'народ', 'family-name': 'народ'}
RELS = {'same', 'ref', 'spec', 'gen', 'mtn', 'mph', 'opp', 'repl', 'e'}
GROUPS = set('PW MK AN BP FD CA DF AV PA MO PT SR QN TM SP EM MT LM SO WH LJ RB GR'.split()) | {'-'}
def build():
    rnd = random.Random(20261201_1050)
    P = json.load(open(D / 'pairs.json')); done = {(i['early']['id'], i['late']['id']) for i in json.load(open(D / 'items.json'))}
    rest = [p for p in P if p['near'] and (p['early']['id'], p['late']['id']) not in done]; rnd.shuffle(rest)
    for k, p in enumerate(rest):
        p['card'] = f'D{2033 + k:04d}'; lt = p['late']
        kind = {'root': 'корень', 'word': 'слово'}.get(lt['kind']) or f"имя: {CLASS.get(lt['speech'], 'прочее')}"
        p['text'] = f"{p['card']} [{kind}] раньше «{p['early']['gloss']}» → позже «{lt['gloss']}»"
    N.mkdir(exist_ok=True); json.dump(rest, open(N / 'items.json', 'w'), ensure_ascii=False)
    text = {p['card']: p['text'] for p in rest}; text.update({i['card']: i['text'] for i in json.load(open(D / 'items.json'))})
    cards = [p['card'] for p in rest]; dbl = sorted(rnd.sample(cards, round(0.2 * len(cards))))
    nb = -(-len(cards) * 6 // 5 // 90); B = [[] for _ in range(nb)]
    for k, c in enumerate(cards): B[k % nb].append(c)
    for k, c in enumerate(dbl): B[(cards.index(c) % nb + 1 + k % (nb - 1)) % nb].append(c)
    ref = [l.split('\t')[0] for l in open(D / 'ann_test_ref.tsv')]
    (N / 'batches').mkdir(exist_ok=True); (N / 'out').mkdir(exist_ok=True); slots = {}
    for b, cs in enumerate(B, 1):
        assert len(set(cs)) == len(cs)
        cal = rnd.sample(ref, 10); allc = cs + cal; rnd.shuffle(allc)
        (N / 'batches' / f'b{b:02d}.txt').write_text('\n'.join(text[c] for c in allc) + '\n'); slots[f'b{b:02d}'] = {'new': cs, 'cal': cal}
    json.dump(slots, open(N / 'slots.json', 'w')); print(nb, 'партий,', len(cards), 'карточек,', len(dbl), 'двойных')
def check():
    S = json.load(open(N / 'slots.json')); R = load(D / 'ann_test_ref.tsv')
    for b, s in S.items():
        f = N / 'out' / f'{b}.tsv'
        if not f.exists(): print(b, 'нет файла'); continue
        A = load(f); need = set(s['new']) | set(s['cal']); miss = need - set(A)
        bad = [c for c in need & set(A) if A[c][1] not in RELS or A[c][2] not in {'0', '1', '2', '3', '-'} or A[c][3] not in GROUPS or A[c][4] not in GROUPS]
        cal = sum(cls(A[c]) == cls(R[c]) for c in s['cal'] if c in A)
        print(b, 'OK' if not miss and len(bad) <= 2 and cal >= 7 else 'ПЛОХО', 'пропуск', len(miss), 'брак', len(bad), f'калибр {cal}/10')
def merge():
    S = json.load(open(N / 'slots.json')); got = {}
    for b, s in S.items():
        A = load(N / 'out' / f'{b}.tsv')
        for c in s['new']: got.setdefault(c, []).append(A[c])
    dbl = {c: v for c, v in got.items() if len(v) == 2}; out = []
    for name, f in [('класс', cls), ('связь', REL), ('dist', lambda r: r[2])]:
        po, k = kappa([f(v[0]) for v in dbl.values()], [f(v[1]) for v in dbl.values()]); out.append(f'{name:6} {100*po:4.1f}%  κ {k:.2f}  (n={len(dbl)})')
    adj = {c: v for c, v in dbl.items() if REL(v[0]) != REL(v[1]) or (cls(v[0]) == 'shift' and v[0][2] != v[1][2])}
    json.dump({c: v[0] for c, v in got.items() if c not in adj}, open(N / 'merged.json', 'w'), ensure_ascii=False)
    json.dump(adj, open(N / 'adjudicate.json', 'w'), ensure_ascii=False)
    out.append(f'итого {len(got)}, к сверке {len(adj)}'); (N / 'agreement.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
if __name__ == '__main__': {'build': build, 'check': check, 'merge': merge}[sys.argv[1]]()
