import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from collections import Counter, defaultdict
import sys
from pathlib import Path
DATA = SAMPLE_DATA
ANN = sys.argv[1] if len(sys.argv) > 1 else 'ann_v2.tsv'
SUFFIX = '' if ANN == 'ann.tsv' else '_' + ANN.split('_', 1)[1].split('.')[0]
ROOT = REPO
S = {s['card']: s for s in json.load(open(DATA / 'sample.json'))}
A = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(DATA / ANN)}
N = dict(l.rstrip('\n').split('\t') for l in open(DATA / 'notes_cls.tsv'))
U = json.load(open(ROOT / 'app' / 'graph_unexpected.json'))['entries']
inU = {i for e in U for i in e['ids']}
rows = []
for k, a in A.items():
    s = S[k]
    if a[1] in ('x', 'e'): continue
    rows.append(dict(card=k, st=s['st'], cell=s['cell'], name=s['stratum'] == 'name', notes=s['notes'], kind=s['kind'],
                     leap=int(a[1]), mech=a[2], src=a[3], tgt=a[4], par=a[5], ncls=N.get(k, ''), lit=s['lit'], inU=s['id'] in inU))
random.seed(11)
def ci(R, f):
    if not R: return '—'
    v = sorted(f(random.choices(R, k=len(R))) for _ in range(2000))
    return f'{f(R):.0f}% [{v[50]:.0f}–{v[1950]:.0f}] n={len(R)}'
pct = lambda p: (lambda R: 100 * sum(1 for r in R if p(r)) / len(R))
ABS = {'EM', 'MT', 'LM', 'SO', 'LJ', 'RB', 'GR'}
CON = {'PW', 'AN', 'AV', 'BP', 'FD', 'CA', 'DF', 'PA', 'WH', 'MK'}
SPA = {'SR', 'MO', 'QN', 'TM'}
out = []
def P(*x): out.append(' '.join(str(y) for y in x))
for grp, cond in [('нарицательные', lambda r: not r['name']), ('имена', lambda r: r['name'])]:
    P('##', grp)
    for st in 'EML':
        R = [r for r in rows if r['st'] == st and cond(r)]
        P(st, 'сдвиг≥1', ci(R, pct(lambda r: r['leap'] >= 1)), '| смелый≥2', ci(R, pct(lambda r: r['leap'] >= 2)))
    if grp == 'нарицательные':
        for c in ['QL', 'GL', 'PME', 'LT/PE13-16', 'Ety', 'M-прочее', 'WPP', 'LotR/S/UT', 'поздние эссе']:
            R = [r for r in rows if r['cell'] == c and cond(r)]
            P('   ', c, 'сдвиг≥1', ci(R, pct(lambda r: r['leap'] >= 1)), '| ≥2', ci(R, pct(lambda r: r['leap'] >= 2)))
P('## с заметкой и без (нарицательные, разметка вслепую)')
for st in 'EML':
    for nb in (True, False):
        R = [r for r in rows if r['st'] == st and not r['name'] and r['notes'] == nb]
        P(st, 'заметка' if nb else 'без', ci(R, pct(lambda r: r['leap'] >= 1)))
SH = [r for r in rows if r['leap'] >= 1]
P('## механизмы среди сдвигов (все страты)')
MG = lambda m: 'mph' if m.startswith('mph') else m
for st in 'EML':
    R = [r for r in SH if r['st'] == st]
    c = Counter(MG(r['mech']) for r in R)
    P(st, len(R), ', '.join(f'{m} {100*n/len(R):.0f}%' for m, n in c.most_common()))
P('## области среди сдвигов')
for st in 'EML':
    R = [r for r in SH if r['st'] == st]
    P(st, 'цель абстр.', ci(R, pct(lambda r: r['tgt'] in ABS)), '| источник абстр.', ci(R, pct(lambda r: r['src'] in ABS)),
      '| источник простр/движ/кол/время', ci(R, pct(lambda r: r['src'] in SPA)), '| источник SP ощущения', ci(R, pct(lambda r: r['src'] == 'SP')))
    P('   конкр.→абстр.', ci(R, pct(lambda r: r['src'] not in ABS and r['tgt'] in ABS)), '| абстр.→конкр.', ci(R, pct(lambda r: r['src'] in ABS and r['tgt'] not in ABS)),
      '| параллель в ест. языках', ci(R, pct(lambda r: r['par'] == 'y')))
    P('   цели:', ', '.join(f'{a} {n}' for a, n in Counter(r['tgt'] for r in R).most_common(8)), '| источники:', ', '.join(f'{a} {n}' for a, n in Counter(r['src'] for r in R).most_common(8)))
P('## объяснения у сдвигов: T — Толкин, S — Штрак, D — заметка без мотивировки, - — нет заметки')
for st in 'EML':
    R = [r for r in SH if r['st'] == st]
    c = Counter(r['ncls'] for r in R)
    P(st, len(R), dict(c), '| (lit.) Толкина', sum(r['lit'] for r in R))
P('## попали ли сдвиги выборки в список неожиданных этимологий')
for st in 'EML':
    R = [r for r in SH if r['st'] == st]; R2 = [r for r in R if r['leap'] >= 2]
    P(st, 'сдвиги в списке', ci(R, pct(lambda r: r['inU'])), '| смелые в списке', ci(R2, pct(lambda r: r['inU'])))
open(DATA / f'results{SUFFIX}.txt', 'w').write('\n'.join(out)); print('\n'.join(out))
json.dump(rows, open(DATA / f'rows{SUFFIX}.json', 'w'), ensure_ascii=False)
