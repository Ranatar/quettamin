"""Root-type batches: the 981 glosses outside my reference once, 20% twice, 10 hidden calibration cards
(my R0041–R0100) per batch -> 04-roots/batches/bN.txt, 04-roots/slots.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from pathlib import Path
R = ROOTS
if __name__ == '__main__':
    rnd = random.Random(20261130_2340)
    items = json.load(open(R / 'items.json')); text = {i['card']: f"{i['card']} «{i['gloss']}»" for i in items}
    ref = [l.split('\t')[0] for l in open(R / 'ann_ref.tsv')]; cal_pool = ref[40:]
    rest = [c for c in text if c not in ref]; rnd.shuffle(rest)
    dbl = sorted(rnd.sample(rest, round(0.2 * len(rest)))); nb = -(-len(rest) * 6 // 5 // 150)
    B = [[] for _ in range(nb)]
    for k, c in enumerate(rest): B[k % nb].append(c)
    for k, c in enumerate(dbl): B[(rest.index(c) % nb + 1 + k % (nb - 1)) % nb].append(c)
    (R / 'batches').mkdir(exist_ok=True); (R / 'out').mkdir(exist_ok=True); slots = {}
    for b, cs in enumerate(B, 1):
        assert len(set(cs)) == len(cs)
        cal = rnd.sample(cal_pool, 10); allc = cs + cal; rnd.shuffle(allc)
        (R / 'batches' / f'b{b}.txt').write_text('\n'.join(text[c] for c in allc) + '\n'); slots[f'b{b}'] = {'new': cs, 'cal': cal}
    json.dump(slots, open(R / 'slots.json', 'w')); print(nb, len(rest), len(dbl))
