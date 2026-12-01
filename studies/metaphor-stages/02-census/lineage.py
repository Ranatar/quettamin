"""Pairs of the same word in two conceptual stages: Eldamo nests a word's precursors inside it (Q. laita- holds
MQ. laita-, which holds its early form). Every ancestor-descendant pair of different stages, both in the census
table, gives one pair; nesting inside one stage (variants, rejected forms) is followed but not paired.
-> 02-census/lineage_pairs.json and the report 02-census/lineage.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, lzma, random, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
C = CENSUS
E = {'ep', 'eq', 'g', 'en', 'et', 'eilk'}; M = {'mp', 'maq', 'mq', 'lin', 'on', 'n', 'mt', 'ilk', 'dan', 'lem', 'tal'}; N = {'np', 'nq', 'ns'}
stage = lambda l: 'E' if l in E else 'M' if l in M else 'N' if l in N else 'L'
root = ET.parse(lzma.open(SOURCE_XML)).getroot()
F = {r['id']: r for r in json.load(open(C / 'final.json')) if r['leap'] != 'e'}
pairs = []
def walk(el, chain):
    for w in el.findall('word'):
        pid = w.get('page-id'); st = stage(w.get('l'))
        node = (pid, st)
        for anc in chain:  # every later-stage ancestor
            if anc[1] != st and anc[1] != 'N' and st != 'N' and anc[0] in F and pid in F:
                pairs.append((anc[0], pid))
        walk(w, chain + [node])
walk(root, [])
ORDER = {'E': 0, 'M': 1, 'L': 2}
P = []
seen = set()
for a, b in pairs:
    x, y = (a, b) if ORDER[F[a]['st']] < ORDER[F[b]['st']] else (b, a)
    if (x, y) in seen: continue
    seen.add((x, y)); P.append((x, y))
json.dump(P, open(C / 'lineage_pairs.json', 'w'))
print('pairs', len(P), Counter(F[x]['st'] + F[y]['st'] for x, y in P))

# ---------- analysis
import re, math
frame = {i['id']: i for i in json.load(open(FRAME))}
ABS = {'EM', 'MT', 'LM', 'SO', 'LJ', 'RB', 'GR'}; HUM = {'MK', 'SO', 'RB'}; AH = ABS | HUM
STOP = set('a an the of to in or and be is as by for with from on at it its one that which noun suffix adjectival adjective verbal prefix'.split())
def toks(s): return {t for t in re.findall(r'[a-z]+', s.lower()) if t not in STOP and len(t) > 2}
def base_toks(i): return toks(' '.join(re.sub(r'^\S+ ', '', b) for b in frame[i]['base']))
def binom_p(k, n):  # two-sided exact sign test
    if n == 0: return 1.0
    m = min(k, n - k); s = sum(math.comb(n, j) for j in range(m + 1)) / 2 ** n
    return min(1.0, 2 * s)
out = []
Pr = lambda *x: out.append(' '.join(str(y) for y in x))
sh = lambda r: int(r['leap']) >= 1
def report(title, S):
    if not S: return
    a = sum(sh(F[x]) for x, y in S); b = sum(sh(F[y]) for x, y in S)
    early_only = sum(sh(F[x]) and not sh(F[y]) for x, y in S); late_only = sum(sh(F[y]) and not sh(F[x]) for x, y in S)
    both = sum(sh(F[x]) and sh(F[y]) for x, y in S)
    Pr(f'{title:58} пар {len(S):4} | сдвиг: раньше {100*a/len(S):4.1f}%, позже {100*b/len(S):4.1f}% | только раньше {early_only:3}, только позже {late_only:3}, оба {both:3} | p={binom_p(early_only, early_only+late_only):.3f}')
for kind in ('EM', 'ML', 'EL'):
    Pr(f'\n## {kind[0]}→{kind[1]}')
    S = [(x, y) for x, y in P if F[x]['st'] + F[y]['st'] == kind]
    C_ = [(x, y) for x, y in S if not F[y]['proper']]
    report('нарицательные, все пары', C_)
    same = [(x, y) for x, y in C_ if F[x]['tgt'] == F[y]['tgt']]
    report('то же значение (одна группа цели)', same)
    report('  … цель абстрактная или «человеческая»', [(x, y) for x, y in same if F[y]['tgt'] in AH])
    report('  … цель прочая (природа, тело, вещи, пространство)', [(x, y) for x, y in same if F[y]['tgt'] not in AH])
    sb = [(x, y) for x, y in same if base_toks(x) & base_toks(y)]; db = [(x, y) for x, y in same if not (base_toks(x) & base_toks(y))]
    report('  … основа та же (глоссы основ пересекаются)', sb)
    report('  … основа сменилась (переэтимологизация)', db)
    report('  … основа сменилась, цель абстрактная/«человеческая»', [(x, y) for x, y in db if F[y]['tgt'] in AH])
    report('имена', [(x, y) for x, y in S if F[y]['proper']])
open(C / 'lineage.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))

# ---------- survival: did the early word reach a later stage?
has_later = {x for x, y in P}  # x is the earlier member of some pair
AllF = [r for r in json.load(open(C / 'final.json')) if r['leap'] != 'e' and not r['proper']]
Pr('\n## Дожило ли слово до следующей концепции (нарицательные)')
random.seed(3)
def ci(S):
    f = lambda S: 100 * sum(sh(r) for r in S) / len(S)
    v = sorted(f(random.choices(S, k=len(S))) for _ in range(1000)); return f'{f(S):4.1f}% [{v[25]:.1f}–{v[975]:.1f}] n={len(S)}'
for st in ('E', 'M'):
    A = [r for r in AllF if r['st'] == st]
    for name, cond in [('абстрактные и «человеческие»', lambda r: r['tgt'] in AH), ('прочие', lambda r: r['tgt'] not in AH)]:
        S = [r for r in A if cond(r)]
        surv = [r for r in S if r['id'] in has_later]; lost = [r for r in S if r['id'] not in has_later]
        Pr(f'{st} {name:30} дожили: {ci(surv)} | не дожили: {ci(lost)}')
# what the cross-section looks like among survivors only
Pr('\n## Доля сдвигов среди абстрактных/«человеческих» слов, только у слов, имеющих пару в другой стадии')
inpair = {i for p in P for i in p}
for st in 'EML':
    S = [r for r in AllF if r['st'] == st and r['tgt'] in AH and r['id'] in inpair]
    O = [r for r in AllF if r['st'] == st and r['tgt'] not in AH and r['id'] in inpair]
    Pr(f'{st} абстр./«человеч.»: {ci(S)} | прочие: {ci(O)}')
open(C / 'lineage.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out[out.index(next(l for l in out if l.startswith('\n## Дожило'))):]))
