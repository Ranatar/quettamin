"""Is the late rise of «thing roots» carried by roots that are new in their stage? Splits the root_style measure
(root glossed by the meaning of its own derivative, Tolkien's glosses only) by whether the derivative's root has a
precursor in an earlier stage (it is the later member of a root pair in 03-drift/pairs.json). -> 02-census/root_new.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from pathlib import Path
from root_style import toks, star, D, F
P = json.load(open(DRIFT / 'pairs.json'))
old = {p['late']['id'] for p in P if p['late']['kind'] == 'root'}
rnd = random.Random(11)
def ci(S, p):
    f = lambda S: 100 * sum(1 for x in S if p(x)) / len(S)
    v = sorted(f(rnd.choices(S, k=len(S))) for _ in range(1000)); return f'{f(S):4.1f}% [{v[25]:.1f}–{v[975]:.1f}] n={len(S)}'
same = lambda i: bool(toks(i['gloss']) & toks(i['base'][0]))
out = ['# Корень назван значением своего производного (глоссы Толкина): корень с предшественником / новый в стадии']
for st, name in (('M', 'средняя'), ('L', 'поздняя')):
    T = [i for i in D if i['st'] == st and not star(i)]
    A = [i for i in T if i['root'] in old]; B = [i for i in T if i['root'] not in old]
    out.append(f'{name:8} с предшественником {ci(A, same)} | новый {ci(B, same)}')
    out.append(f'         корней: с предшественником {len({i["root"] for i in A})}, новых {len({i["root"] for i in B})}')
(CENSUS / 'root_new.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
# the same roots on both sides: derivatives of the earlier and of the later member of each root pair
out.append('\n# Те же корни по обе стороны пары: производные раннего члена пары и позднего (глоссы Толкина)')
for step, a, b in (('EM', 'E', 'M'), ('ML', 'M', 'L')):
    pr = [p for p in P if p['step'] == step and p['late']['kind'] == 'root' and p['early']['kind'] == 'root']
    e_ids = {p['early']['id'] for p in pr}; l_ids = {p['late']['id'] for p in pr}
    A = [i for i in D if i['st'] == a and not star(i) and i['root'] in e_ids]; B = [i for i in D if i['st'] == b and not star(i) and i['root'] in l_ids]
    out.append(f'{step}: раньше {ci(A, same)} | позже {ci(B, same)}  (пар корней {len(pr)})')
(CENSUS / 'root_new.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out[-3:]))
# the same, with only the first sense of the root gloss: does the late rise come from longer, mixed root glosses?
import re
first = lambda b: re.split(r'[;,]', b[3:].strip('»'))[0]
same1 = lambda i: bool(toks(i['gloss']) & toks(first(i['base'][0])))
out.append('\n# То же, но по первому значению глоссы корня (длина глосс корня растёт: 1,45 → 1,70 → 2,36 значения в парах)')
for step, a, b in (('EM', 'E', 'M'), ('ML', 'M', 'L')):
    pr = [p for p in P if p['step'] == step and p['late']['kind'] == 'root' and p['early']['kind'] == 'root']
    e_ids = {p['early']['id'] for p in pr}; l_ids = {p['late']['id'] for p in pr}
    A = [i for i in D if i['st'] == a and not star(i) and i['root'] in e_ids]; B = [i for i in D if i['st'] == b and not star(i) and i['root'] in l_ids]
    out.append(f'{step}: раньше {ci(A, same1)} | позже {ci(B, same1)}')
(CENSUS / 'root_new.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out[-3:]))
