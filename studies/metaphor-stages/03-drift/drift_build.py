"""Drift census batches: every item outside the pilot and the test set once, 20% twice (in different batches),
plus 10 hidden calibration cards from the test reference per batch. -> 03-drift/batches/bNN.txt, 03-drift/slots.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from pathlib import Path
D = DRIFT
if __name__ == '__main__':
    rnd = random.Random(20261130_2350)
    items = json.load(open(D / 'items.json')); text = {i['card']: i['text'] for i in items}
    done = {l.split('\t')[0] for f in ('ann_pilot.tsv', 'ann_test_ref.tsv') for l in open(D / f)}
    rest = [c for c in text if c not in done]; rnd.shuffle(rest)
    dbl = set(rnd.sample(rest, round(0.2 * len(rest))))
    nb = -(-len(rest) * 6 // 5 // 90)
    batches = [[] for _ in range(nb)]
    for k, c in enumerate(rest): batches[k % nb].append(c)
    for k, c in enumerate(sorted(dbl)):
        b = (rest.index(c) % nb + 1 + k % (nb - 1)) % nb; batches[b].append(c)
    ref = [l.split('\t')[0] for l in open(D / 'ann_test_ref.tsv')]
    (D / 'batches').mkdir(exist_ok=True); (D / 'out').mkdir(exist_ok=True); slots = {}
    for b, cs in enumerate(batches, 1):
        cal = rnd.sample(ref, 10); allc = cs + cal; rnd.shuffle(allc)
        assert len(set(cs)) == len(cs)
        (D / 'batches' / f'b{b:02d}.txt').write_text('\n'.join(text[c] for c in allc) + '\n')
        slots[f'b{b:02d}'] = {'new': cs, 'cal': cal}
    json.dump(slots, open(D / 'slots.json', 'w'))
    n = sum(len(s['new']) for s in slots.values()); print(nb, 'партий,', len(rest), 'карточек,', n, 'мест,', len(dbl), 'двойных')
