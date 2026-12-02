"""Census results by stage, source, kind, domain and mechanism, with 95% bootstrap intervals -> 02-census/results.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from collections import Counter, defaultdict
from pathlib import Path
C = CENSUS
R = [r for r in json.load(open(C / 'final.json')) if r['leap'] != 'e']
for r in R: r['L'] = int(r['leap'])
# the list as it was before the study (00-survey/list-1077): the live list has since taken in the study's own
# candidates (mode/) and more, so measured against it the share would count the study's finds
U = json.load(open(ROOT / '00-survey' / 'list-1077' / 'graph_unexpected.json'))['entries']
inU = {i for e in U for i in e['ids']}
for r in R: r['inU'] = r['id'] in inU
random.seed(7)
def ci(S, p, n=1000):
    if not S: return '—'
    f = lambda S: 100 * sum(1 for r in S if p(r)) / len(S)
    v = sorted(f(random.choices(S, k=len(S))) for _ in range(n))
    return f'{f(S):4.1f}% [{v[25]:.1f}–{v[975]:.1f}]'
ST = {'E': 'ранняя', 'M': 'средняя', 'L': 'поздняя'}
CELLS = ['QL', 'GL', 'PME', 'LT/PE13-16', 'Ety', 'M-прочее', 'WPP', 'LotR/S/UT', 'поздние эссе', 'L-прочее']
NAT = {'PW', 'AV', 'AN'}; HUM = {'MK', 'SO', 'RB'}; ABS = {'EM', 'MT', 'LM', 'SO', 'LJ', 'RB', 'GR'}
SPA = {'SR', 'MO', 'QN', 'TM'}
MG = lambda m: 'mph' if m.startswith('mph') else m
out = []
P = lambda *x: out.append(' '.join(str(y) for y in x))
shift = lambda r: r['L'] >= 1; bold = lambda r: r['L'] >= 2
P('# Сплошная разметка: 9820 слов рамки, оценено', len(R))
for grp, cond in [('нарицательные', lambda r: not r['proper']), ('имена', lambda r: r['proper'])]:
    P(f'\n## {grp}: сдвиг ≥1 | смелый ≥2')
    for st in 'EML':
        S = [r for r in R if r['st'] == st and cond(r)]
        P(f'{ST[st]:8} n={len(S):5}  {ci(S, shift)}  |  {ci(S, bold)}')
    if grp == 'нарицательные':
        for c in CELLS:
            S = [r for r in R if r['cell'] == c and cond(r)]
            if len(S) >= 50: P(f'   {c:13} n={len(S):5}  {ci(S, shift)}  |  {ci(S, bold)}')
        P('  по типу (производные / сложения):')
        for st in 'EML':
            for k in ('derivative', 'compound'):
                S = [r for r in R if r['st'] == st and cond(r) and r['kind'] == k]
                P(f'   {ST[st]:8} {k:10} n={len(S):5}  {ci(S, shift)}  |  {ci(S, bold)}')
P('\n## с заметкой Штрака и без (нарицательные): доля сдвигов')
for st in 'EML':
    P(ST[st], 'заметка:', ci([r for r in R if r['st'] == st and not r['proper'] and r['notes']], shift),
      '| без:', ci([r for r in R if r['st'] == st and not r['proper'] and not r['notes']], shift))
SH = [r for r in R if shift(r)]
P('\n## механизмы среди сдвигов')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]; c = Counter(MG(r['mech']) for r in S)
    P(f'{ST[st]:8} n={len(S):5} ' + ', '.join(f'{m} {100*n/len(S):.0f}%' for m, n in c.most_common()))
P('\n## куда направлен сдвиг (все сдвиги)')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]
    P(f'{ST[st]:8} природа {ci(S, lambda r: r["tgt"] in NAT)} | люди/общество/вера {ci(S, lambda r: r["tgt"] in HUM)} | абстрактное {ci(S, lambda r: r["tgt"] in ABS)}')
P('  то же по типу:')
for k in ('derivative', 'compound'):
    for st in 'EML':
        S = [r for r in SH if r['st'] == st and r['kind'] == k]
        P(f'   {k:10} {ST[st]:8} природа {ci(S, lambda r: r["tgt"] in NAT)} | люди/общ./вера {ci(S, lambda r: r["tgt"] in HUM)}')
P('  то же только нарицательные:')
for st in 'EML':
    S = [r for r in SH if r['st'] == st and not r['proper']]
    P(f'   {ST[st]:8} природа {ci(S, lambda r: r["tgt"] in NAT)} | люди/общ./вера {ci(S, lambda r: r["tgt"] in HUM)}')
P('  доля сдвигов внутри области цели (все слова):')
for st in 'EML':
    A = [r for r in R if r['st'] == st]
    P(f'   {ST[st]:8} природа {ci([r for r in A if r["tgt"] in NAT], shift)} | люди/общ./вера {ci([r for r in A if r["tgt"] in HUM], shift)} | абстрактное {ci([r for r in A if r["tgt"] in ABS], shift)}')
P('\n## откуда (источник сдвига)')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]
    P(f'{ST[st]:8} простр./движ./кол./время {ci(S, lambda r: r["src"] in SPA)} | ощущения SP {ci(S, lambda r: r["src"] == "SP")} | абстрактное {ci(S, lambda r: r["src"] in ABS)} | природа {ci(S, lambda r: r["src"] in NAT)}')
    P(f'         конкр.→абстр. {ci(S, lambda r: r["src"] not in ABS and r["tgt"] in ABS)} | абстр.→конкр. {ci(S, lambda r: r["src"] in ABS and r["tgt"] not in ABS)}')
P('\n## главные переходы (группа → группа), доля среди сдвигов стадии')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]; c = Counter((r['src'], r['tgt']) for r in S if r['src'] != r['tgt'])
    P(f'{ST[st]:8} ' + ', '.join(f'{a}→{b} {100*n/len(S):.1f}%' for (a, b), n in c.most_common(12)))
P('\n## параллель в естественных языках и объяснение')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]
    P(f'{ST[st]:8} параллель {ci(S, lambda r: r["par"] == "y")} | среди смелых: {ci([r for r in S if bold(r)], lambda r: r["par"] == "y")} | (lit.) Толкина {ci(S, lambda r: r["lit"])}')
P('\n## список неожиданных этимологий: доля сдвигов сплошной разметки, вошедших в него')
for st in 'EML':
    S = [r for r in SH if r['st'] == st]
    P(f'{ST[st]:8} сдвиги {ci(S, lambda r: r["inU"])} | смелые {ci([r for r in S if bold(r)], lambda r: r["inU"])}')

P('\n# Только нарицательные слова')
SC = [r for r in SH if not r['proper']]
RC = [r for r in R if not r['proper']]
for st in 'EML':
    S = [r for r in SC if r['st'] == st]; c = Counter(MG(r['mech']) for r in S)
    P(f'{ST[st]:8} n={len(S):5} механизмы: ' + ', '.join(f'{m} {100*n/len(S):.0f}%' for m, n in c.most_common()))
for st in 'EML':
    S = [r for r in SC if r['st'] == st]
    P(f'{ST[st]:8} цель абстрактна {ci(S, lambda r: r["tgt"] in ABS)} | конкр.→абстр. {ci(S, lambda r: r["src"] not in ABS and r["tgt"] in ABS)} | абстр.→конкр. {ci(S, lambda r: r["src"] in ABS and r["tgt"] not in ABS)}')
    P(f'         источник простр./движ./кол./время {ci(S, lambda r: r["src"] in SPA)} | ощущения {ci(S, lambda r: r["src"] == "SP")} | тело {ci(S, lambda r: r["src"] == "BP")} | параллель {ci(S, lambda r: r["par"] == "y")}')
P('  доля сдвигов внутри области цели:')
for st in 'EML':
    A = [r for r in RC if r['st'] == st]
    P(f'   {ST[st]:8} природа {ci([r for r in A if r["tgt"] in NAT], shift)} | люди/общ./вера {ci([r for r in A if r["tgt"] in HUM], shift)} | абстрактное {ci([r for r in A if r["tgt"] in ABS], shift)} | тело {ci([r for r in A if r["tgt"] == "BP"], shift)}')
P('  доля области среди слов стадии (состав словаря):')
for st in 'EML':
    A = [r for r in RC if r['st'] == st]
    P(f'   {ST[st]:8} природа {ci(A, lambda r: r["tgt"] in NAT)} | люди/общ./вера {ci(A, lambda r: r["tgt"] in HUM)} | абстрактное {ci(A, lambda r: r["tgt"] in ABS)}')
for st in 'EML':
    S = [r for r in SC if r['st'] == st]; c = Counter((r['src'], r['tgt']) for r in S if r['src'] != r['tgt'])
    P(f'{ST[st]:8} переходы: ' + ', '.join(f'{a}→{b} {100*n/len(S):.1f}%' for (a, b), n in c.most_common(10)))
P('\n# Только имена')
SN = [r for r in SH if r['proper']]
for st in 'EML':
    S = [r for r in SN if r['st'] == st]; c = Counter(MG(r['mech']) for r in S)
    P(f'{ST[st]:8} n={len(S):5} ' + ', '.join(f'{m} {100*n/len(S):.0f}%' for m, n in c.most_common()) + f' | люди/общ./вера {ci(S, lambda r: r["tgt"] in HUM)} | природа {ci(S, lambda r: r["tgt"] in NAT)}')

open(C / 'results.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
