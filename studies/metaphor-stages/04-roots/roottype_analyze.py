"""Root type: check batches, merge (doubles -> κ; disagreements -> 04-roots/adjudicate.json), then, once
04-roots/adj_mine.tsv exists, analyse type transitions in all root pairs -> 04-roots/results.txt, final.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, sys
from collections import Counter
from math import comb
from pathlib import Path
from stats import kappa
R = ROOTS
TYPES = {'act', 'qual', 'thing', 'abst', 'rel', 'e'}
NOM = {'thing', 'abst'}; PRED = {'act', 'qual'}
def load(f): return {l.split('\t')[0]: (l.rstrip('\n').split('\t') + [''] * 4)[:4] for l in open(f) if l.strip()}
def sign(a, b):
    n = a + b; k = max(a, b); return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n) if n else 1.0
if __name__ == '__main__':
    S = json.load(open(R / 'slots.json')); ref = load(R / 'ann_ref.tsv'); got = {}; out = []
    for b, s in S.items():
        f = R / 'out' / f'{b}.tsv'
        if not f.exists(): print(b, 'нет файла'); continue
        A = load(f); miss = (set(s['new']) | set(s['cal'])) - set(A); bad = [c for c in A if A[c][1] not in TYPES]
        cal = sum(A.get(c, [''] * 4)[1] == ref[c][1] for c in s['cal'])
        print(b, 'OK' if not miss and len(bad) <= 2 and cal >= 7 else 'ПЛОХО', 'пропуск', len(miss), 'брак', len(bad), 'калибр', f'{cal}/10')
        for c in s['new']:
            if c in A: got.setdefault(c, []).append(A[c])
    dbl = {c: v for c, v in got.items() if len(v) == 2}
    po, k = kappa([v[0][1] for v in dbl.values()], [v[1][1] for v in dbl.values()])
    po2, k2 = kappa([v[0][1] in NOM for v in dbl.values()], [v[1][1] in NOM for v in dbl.values()])
    out.append(f'согласие двойных (n={len(dbl)}): тип {100*po:.1f}% κ {k:.2f}; имя/не имя {100*po2:.1f}% κ {k2:.2f}')
    adj = {c: v for c, v in dbl.items() if v[0][1] != v[1][1]}
    json.dump(adj, open(R / 'adjudicate.json', 'w'), ensure_ascii=False)
    out.append(f'к сверке {len(adj)}'); print('\n'.join(out))
    if not (R / 'adj_mine.tsv').exists(): sys.exit()
    T = {c: v[0][1] for c, v in got.items()}; T.update({c: r[1] for c, r in ref.items()}); T.update({c: r[1] for c, r in load(R / 'adj_mine.tsv').items()})
    MX = {c: v[0][2] for c, v in got.items()}; MX.update({c: r[2] for c, r in ref.items()}); MX.update({c: r[2] for c, r in load(R / 'adj_mine.tsv').items()})
    items = json.load(open(R / 'items.json')); G = {i['gloss']: T[i['card']] for i in items}; GM = {i['gloss']: MX[i['card']] == 'y' for i in items}
    assert len(T) == len(items)
    P = [p for p in json.load(open(DRIFT / 'pairs.json')) if p['late']['kind'] == 'root']
    rows = [dict(step=p['step'], near=p['near'], e=p['early'], l=p['late'], te=G[p['early']['gloss']], tl=G[p['late']['gloss']]) for p in P]
    json.dump({'types': G, 'pairs': [{k: r[k] for k in ('step', 'near', 'te', 'tl')} | {'ev': r['e']['v'], 'lv': r['l']['v'], 'eg': r['e']['gloss'],
               'lg': r['l']['gloss'], 'el': r['e']['l'], 'll': r['l']['l'], 'lid': r['l']['id']} for r in rows]}, open(R / 'final.json', 'w'), ensure_ascii=False)
    out.append('\n== Тип корня в парах «раньше → позже» (все 819 пар корней, связанных в Eldamo)')
    for st in ('EM', 'ML', 'EL'):
        Rs = [r for r in rows if r['step'] == st]
        ce, cl = Counter(r['te'] for r in Rs), Counter(r['tl'] for r in Rs); n = len(Rs)
        out.append(f'  {st} n={n}  раньше: ' + ' '.join(f'{t} {100*ce[t]/n:.0f}%' for t in ('act', 'qual', 'thing', 'abst', 'rel'))
                   + '  |  позже: ' + ' '.join(f'{t} {100*cl[t]/n:.0f}%' for t in ('act', 'qual', 'thing', 'abst', 'rel')))
        for lab, sub in (('все пары', Rs), ('глосса изменилась', [r for r in Rs if not r['near']]),
                         ('без смешанных глосс', [r for r in Rs if not GM[r['e']['gloss']] and not GM[r['l']['gloss']]])):
            pn = sum(r['te'] in PRED and r['tl'] in NOM for r in sub); np_ = sum(r['te'] in NOM and r['tl'] in PRED for r in sub)
            out.append(f'     {lab:18} n={len(sub)}: признак/действие → имя {pn}, имя → признак/действие {np_}, p = {sign(pn, np_):.3f}')
        tr = Counter((r['te'], r['tl']) for r in Rs if r['te'] != r['tl'])
        out.append('     смены типа: ' + ', '.join(f'{a}→{b} {k}' for (a, b), k in tr.most_common(10)))
    for st in ('EM', 'ML', 'EL'):
        out.append(f'\n== Примеры {st}: признак/действие → имя и обратно')
        for a, b in ((PRED, NOM), (NOM, PRED)):
            ex = [r for r in rows if r['step'] == st and r['te'] in a and r['tl'] in b][:8]
            out.append('  ' + '; '.join(f"{r['e']['v']} «{r['e']['gloss'][:30]}» → {r['l']['v']} «{r['l']['gloss'][:30]}»" for r in ex))
    (R / 'results.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
