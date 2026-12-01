"""Drift analysis: how meanings changed between concepts, by step (E→M, M→L, E→L), kind (word/root/name) and the
source of the earlier form. Near pairs are a 10% sample and weigh ~10. -> 03-drift/results.txt, 03-drift/rows.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, pickle, random
from collections import Counter, defaultdict
from pathlib import Path
from drift_agree import cls
D = DRIFT
THING = set('PW AN BP FD CA DF AV'.split()); ACT = set('PA MO'.split())
CONC = THING | ACT | {'MK'}; ABST = set('EM MT LM SO LJ RB GR TM QN'.split())
def cell(refs, st):
    r = set(refs)
    if st == 'E':
        if 'PME' in r: return 'PME'
        if r & {'QL', 'PE12'}: return 'QL'
        if r & {'GL', 'PE11'}: return 'GL'
        return 'E-прочее'
    if st == 'M': return 'Ety' if r & {'Ety', 'EtyAC'} else 'M-прочее'
    return 'L'
if __name__ == '__main__':
    W, _ = pickle.load(open(WORDS, 'rb'))
    items = json.load(open(D / 'items.json')); F = json.load(open(D / 'final.json')); P = json.load(open(D / 'pairs.json'))
    # the rest of the near pairs (drift_near.py), when annotated: then every pair is in and no weights are needed
    NE = D / 'near' / 'merged.json'
    if NE.exists():
        from drift_agree import load as _load
        NM = json.load(open(NE)); NM.update(_load(D / 'near' / 'adj_mine.tsv'))
        near_items = json.load(open(D / 'near' / 'items.json')); items = items + near_items; F = dict(F, **NM)
    nn = Counter(p['near'] for p in P); ns = Counter(i['near'] for i in items); WN = nn[True] / ns[True]
    assert not NE.exists() or WN == 1.0
    rows = []
    for i in items:
        a = F[i['card']]; e = i['early']
        rows.append(dict(card=i['card'], text=i['text'], step=i['step'], kind=i['late']['kind'], near=i['near'], w=WN if i['near'] else 1.0,
                         cls=cls(a), rel=a[1], dist=a[2], src=a[3], tgt=a[4], par=a[5], motive=a[7],
                         cell=cell(W[e['id']]['refs'] if e['id'] in W else [], e['st']), ev=e['v'], lv=i['late']['v']))
    json.dump(rows, open(D / 'rows.json', 'w'), ensure_ascii=False)
    rnd = random.Random(7); out = []
    def share(R, f):
        t = sum(r['w'] for r in R); return 100 * sum(r['w'] for r in R if f(r)) / t if t else float('nan')
    def ci(R, f, B=1000):
        if not R: return float('nan'), float('nan'), float('nan')
        A = [r for r in R if not r['near']]; N = [r for r in R if r['near']]; v = []
        for _ in range(B):
            v.append(share([rnd.choice(A) for _ in A] + [rnd.choice(N) for _ in N], f))
        v.sort(); return share(R, f), v[int(.025 * B)], v[int(.975 * B)]
    def line(name, R, f):
        s, lo, hi = ci(R, f); return f'  {name:22} {s:5.1f}% [{lo:4.1f}–{hi:4.1f}]  n={len(R)} (вес {sum(r["w"] for r in R):.0f})'
    SH = lambda r: r['cls'] == 'shift'; RP = lambda r: r['cls'] == 'repl'
    out.append('== Доля сдвига значения (без замен и неоценимого) и доля замен, взвешено с учётом 10% выборки близких пар')
    for st in ('EM', 'ML', 'EL'):
        for k in ('word', 'root', 'name', None):
            R = [r for r in rows if r['step'] == st and (k is None or r['kind'] == k) and r['cls'] != 'e']
            out.append(line(f'{st} {k or "все"} сдвиг', R, SH)); out.append(line(f'{st} {k or "все"} замена', R, RP))
    out.append('\n== Вклад близких пар (глоссы почти совпали): доля сдвигов среди них и среди изменившихся; далёкие сдвиги (dist≥2) на 1000 форм')
    for st in ('EM', 'ML', 'EL'):
        R = [r for r in rows if r['step'] == st and r['cls'] != 'e']
        nr = [r for r in R if r['near']]; cr = [r for r in R if not r['near']]
        far = sum(r['w'] for r in R if r['cls'] == 'shift' and r['dist'] in '23') / sum(r['w'] for r in R) * 1000
        out.append(f'  {st}: близкие {share(nr, SH):4.1f}% (n={len(nr)}), изменившиеся {share(cr, SH):4.1f}% (n={len(cr)}), далёких {far:.0f}‰')
    out.append('\n== Род сдвига (только сдвиги): доли spec/gen/mtn/mph/opp, далёких (dist≥2) и с параллелью')
    for st in ('EM', 'ML', 'EL'):
        R = [r for r in rows if r['step'] == st and r['cls'] == 'shift']; c = Counter(r['rel'] for r in R); n = len(R)
        out.append(f'  {st} n={n}: ' + ' '.join(f'{k} {100*c[k]/n:.0f}%' for k in ('spec', 'gen', 'mtn', 'mph', 'opp'))
                   + f' | dist≥2 {100*sum(r["dist"] in "23" for r in R)/n:.0f}% | par {100*sum(r["par"]=="y" for r in R)/n:.0f}%')
        for k in ('word', 'root', 'name'):
            Rk = [r for r in R if r['kind'] == k]; ck = Counter(r['rel'] for r in Rk); m = len(Rk) or 1
            out.append(f'     {k:5} n={len(Rk)}: ' + ' '.join(f'{x} {100*ck[x]/m:.0f}%' for x in ('spec', 'gen', 'mtn', 'mph', 'opp'))
                       + f' | dist≥2 {100*sum(r["dist"] in "23" for r in Rk)/m:.0f}%')
    out.append('\n== Направление: сдвиги между группами, конкретное (вещи, действия, люди) ↔ отвлечённое')
    for st in ('EM', 'ML', 'EL'):
        R = [r for r in rows if r['step'] == st and r['cls'] == 'shift' and r['src'] != r['tgt']]
        ca = sum(r['src'] in CONC and r['tgt'] in ABST for r in R); ac = sum(r['src'] in ABST and r['tgt'] in CONC for r in R)
        out.append(f'  {st}: межгрупповых {len(R)}, конкр→отвл {ca}, отвл→конкр {ac}')
    out.append('\n== Корни: действие ↔ вещь (по группам прежнего и нового значения, все сдвиги и замены корней)')
    for st in ('EM', 'ML', 'EL'):
        R = [r for r in rows if r['step'] == st and r['kind'] == 'root' and r['cls'] in ('shift', 'repl')]
        at = sum(r['src'] in ACT and r['tgt'] in THING for r in R); ta = sum(r['src'] in THING and r['tgt'] in ACT for r in R)
        out.append(f'  {st}: n={len(R)}, действие→вещь {at}, вещь→действие {ta}')
    out.append('\n== По источнику прежней формы (слова и имена, без корней)')
    for c in ('QL', 'GL', 'PME', 'E-прочее', 'Ety', 'M-прочее'):
        R = [r for r in rows if r['cell'] == c and r['kind'] != 'root' and r['cls'] != 'e']
        if R: out.append(line(c + ' сдвиг', R, SH)); out.append(line(c + ' замена', R, RP))
    out.append('\n== Группы, откуда и куда уходят значения (сдвиги, топ-12 пар src→tgt с src≠tgt)')
    c = Counter((r['src'], r['tgt']) for r in rows if r['cls'] == 'shift' and r['src'] != r['tgt'])
    out.append('  ' + ', '.join(f'{a}→{b} {n}' for (a, b), n in c.most_common(12)))
    (D / 'results.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
