"""Merge census outputs: one record per word, both readings for words annotated twice, agreement on the twice set,
and the list of cards for the adjudication pass (twice with a shift disagreement, and every bold reading, leap >= 2).
-> 02-census/merged.json, 02-census/agreement.txt, 02-census/adjudicate.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from collections import Counter, defaultdict
from pathlib import Path
C = CENSUS
slots = json.load(open(C / 'slots.json'))
reads = defaultdict(list)
calib = []
ref = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(SAMPLE_DATA / 'ann_v2.tsv')}
for f in sorted((C / 'out').glob('b*.tsv')):
    for l in open(f):
        if not l.strip(): continue
        r = l.rstrip('\n').split('\t'); r += [''] * (8 - len(r))
        s = slots[r[0]]
        rec = dict(slot=r[0], batch=s['batch'], leap=r[1], mech=r[2], src=r[3], tgt=r[4], par=r[5], conf=r[6], motive=r[7])
        if s['ref']: calib.append((rec, ref[s['ref']]))
        else: reads[s['id']].append(rec)
sh = lambda x: 'e' if x == 'e' else ('0' if x == '0' else '1+')
MG = lambda m: 'mph' if m.startswith('mph') else m
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe)
out = []
tw = [v for v in reads.values() if len(v) == 2]
for name, f in [('сдвиг есть/нет', lambda r: sh(r['leap'])), ('балл', lambda r: r['leap']), ('смелый ≥2', lambda r: r['leap'] in ('2', '3')),
                ('механизм', lambda r: MG(r['mech'])), ('куда', lambda r: r['tgt']), ('откуда', lambda r: r['src'])]:
    po, k = kappa([f(a) for a, b in tw], [f(b) for a, b in tw]); out.append(f'двойные ({len(tw)}), {name}: {100*po:.0f}%, κ {k:.2f}')
both = [(a, b) for a, b in tw if sh(a['leap']) == sh(b['leap']) == '1+']
po, k = kappa([MG(a['mech']) for a, b in both], [MG(b['mech']) for a, b in both]); out.append(f'механизм там, где оба видят сдвиг ({len(both)}): {100*po:.0f}%, κ {k:.2f}')
po, k = kappa([sh(r['leap']) for r, R in calib], [sh(R[1]) for r, R in calib]); out.append(f'проверочные карточки ({len(calib)}) против эталона, сдвиг: {100*po:.0f}%, κ {k:.2f}')
po, k = kappa([MG(r['mech']) for r, R in calib], [MG(R[2]) for r, R in calib]); out.append(f'проверочные карточки против эталона, механизм: {100*po:.0f}%, κ {k:.2f}')
adj = {}
for wid, v in reads.items():
    why = []
    if len(v) == 2 and sh(v[0]['leap']) != sh(v[1]['leap']): why.append('расхождение')
    if any(r['leap'] in ('2', '3') for r in v): why.append('смелый')
    if why: adj[wid] = why
out.append(f'слов {len(reads)}, на сверку {len(adj)}: ' + str(Counter(' + '.join(w) for w in adj.values())))
json.dump(reads, open(C / 'merged.json', 'w'), ensure_ascii=False)
json.dump(adj, open(C / 'adjudicate.json', 'w'), ensure_ascii=False)
open(C / 'agreement.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
