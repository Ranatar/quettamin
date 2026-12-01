import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, re
from pathlib import Path

items = json.load(open(FRAME))
rnd = random.Random(20261130)
CELLS = ['QL', 'GL', 'PME', 'LT/PE13-16', 'Ety', 'M-прочее', 'WPP', 'LotR/S/UT', 'поздние эссе']
S = []
for c in CELLS:
    for nb in (True, False):
        pool = [i for i in items if i['cell'] == c and not i['proper'] and i['notes'] == nb]
        S += [dict(i, stratum='common') for i in rnd.sample(pool, 25)]
for st in 'EML':
    pool = [i for i in items if i['st'] == st and i['proper']]
    S += [dict(i, stratum='name') for i in rnd.sample(pool, 30)]
rnd.shuffle(S)
for k, s in enumerate(S): s['card'] = f'C{k+1:03d}'
json.dump(S, open(SAMPLE_DATA / 'sample.json', 'w'), ensure_ascii=False, indent=0)
def card(s):
    base = s['base'] if s['kind'] == 'derivative' else [re.sub(r'^\S+ ', '', b) for b in s['base']]
    t = f"{s['card']} [{ 'имя' if s['proper'] else s['kind'][:4]}] «{s['gloss']}» ⟵ " + ' + '.join(base)
    if s.get('family'): t += '  | гнездо: ' + '; '.join(f'«{g}»' for g in s['family'])
    return t
open(SAMPLE_DATA / 'cards.txt', 'w').write('\n'.join(card(s) for s in S))
print(len(S))
