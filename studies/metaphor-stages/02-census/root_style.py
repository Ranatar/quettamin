"""How roots are glossed in each stage: is a root glossed by the meaning of its own derivative (a «thing root»,
√ snake > snake) or by a primitive quality or action from which the word is named? For every derivative of the
frame, does the root gloss share a content word with the derivative's gloss; and per root, share of its family.
-> 02-census/root_style.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, re, random
from collections import defaultdict
from pathlib import Path
C = CENSUS
STOP = set('a an the of to in or and be is as by for with from on at it its one that which make made thing something who very out up down off over into become cause have get go'.split())
def stem(t): return re.sub(r'(ing|ed|es|s|ness|er|ly)$', '', t)
def toks(s): return {stem(t) for t in re.findall(r'[a-z]+', re.sub(r'\(.*?\)|\[.*?\]', ' ', s.lower())) if t not in STOP and len(t) > 2}
frame = {i['id']: i for i in json.load(open(FRAME))}
F = {r['id']: r for r in json.load(open(C / 'final.json')) if r['leap'] != 'e'}
random.seed(5)
def ci(S, p):
    f = lambda S: 100 * sum(1 for x in S if p(x)) / len(S)
    v = sorted(f(random.choices(S, k=len(S))) for _ in range(1000)); return f'{f(S):4.1f}% [{v[25]:.1f}–{v[975]:.1f}] n={len(S)}'
out = []
CELLS = {'E': ['QL', 'GL', 'PME', 'LT/PE13-16'], 'M': ['Ety', 'M-прочее'], 'L': ['WPP', 'LotR/S/UT', 'поздние эссе', 'L-прочее']}
ST = {'E': 'ранняя', 'M': 'средняя', 'L': 'поздняя'}
D = [i for i in frame.values() if i['kind'] == 'derivative' and not i['proper'] and i['id'] in F]
same = lambda i: bool(toks(i['gloss']) & toks(i['base'][0]))
out.append('# Глосса корня совпадает по слову с глоссой производного (корень назван значением слова)')
for st in 'EML':
    S = [i for i in D if i['st'] == st]
    out.append(f'{ST[st]:8} {ci(S, same)} | сдвиг среди совпадающих: {ci([i for i in S if same(i)], lambda i: int(F[i["id"]]["leap"]) >= 1)} | среди несовпадающих: {ci([i for i in S if not same(i)], lambda i: int(F[i["id"]]["leap"]) >= 1)}')
    for c in CELLS[st]:
        SS = [i for i in S if i['cell'] == c]
        if len(SS) >= 50: out.append(f'   {c:13} {ci(SS, same)}')
open(C / 'root_style.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
out.append('\n# Только глоссы корней, данные Толкином (без звёздочки издателя)')
star = lambda i: i['base'][0].startswith('√ «*') or '«*' in i['base'][0][:5]
for st in 'EML':
    S = [i for i in D if i['st'] == st]
    T = [i for i in S if not star(i)]
    out.append(f'{ST[st]:8} доля глосс корня со звёздочкой {ci(S, star)} | без звёздочки: корень назван значением слова {ci(T, same)} | '
               f'сдвиг: у «вещных» {ci([i for i in T if same(i)], lambda i: int(F[i["id"]]["leap"]) >= 1)}, у прочих {ci([i for i in T if not same(i)], lambda i: int(F[i["id"]]["leap"]) >= 1)}')
open(C / 'root_style.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[-4:]))
