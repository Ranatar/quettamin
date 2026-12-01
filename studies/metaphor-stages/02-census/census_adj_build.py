"""Adjudication batches: each card shows the word as in the census and the readings it got, under fresh ids."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, string
from pathlib import Path
import re
from cards_v2 import CLASS, W
C = CENSUS
rnd = random.Random(20261130_2300)
def card_text(it, cid):  # as census_build.card_text (that module rebuilds the batches when imported)
    base = it['base'] if it['kind'] == 'derivative' else [re.sub(r'^\S+ ', '', b) for b in it['base']]
    tag = f"имя: {CLASS.get(W[it['id']]['speech'], 'прочее')}" if it['proper'] else it['kind'][:4]
    t = f"{cid} [{tag}] «{it['gloss']}» ⟵ " + ' + '.join(base)
    if it.get('family'): t += '  | гнездо: ' + '; '.join(f'«{g}»' for g in it['family'])
    return t
frame = {i['id']: i for i in json.load(open(FRAME))}
reads = json.load(open(C / 'merged.json')); adj = json.load(open(C / 'adjudicate.json'))
ids = sorted(adj); rnd.shuffle(ids)
amap = {}; lines = []
for k, wid in enumerate(ids):
    aid = 'J' + ''.join(rnd.choice(string.ascii_uppercase + string.digits) for _ in range(4))
    amap[aid] = wid
    t = card_text(frame[wid], aid)
    rs = ' || '.join(f"чтение {n+1}: {r['leap']} {r['mech']} {r['src']}→{r['tgt']} par={r['par']} «{r['motive']}»" for n, r in enumerate(reads[wid]))
    lines.append(t + '\n    ' + rs)
per = -(-len(lines) // 4)
for b in range(4):
    open(C / 'adj' / f'a{b+1}.txt', 'w').write('\n'.join(lines[b*per:(b+1)*per]) + '\n')
json.dump(amap, open(C / 'adj_map.json', 'w'))
print(len(lines), per)
