"""Census batches: every frame word not yet in the sample, 20% of them twice (in batches of other waves), and 10
reference cards of 01-sample/data/ann_v2.tsv (anchors excluded) hidden in each batch. Slots get random ids, so nothing on a
card tells a census word from a reference card or a repeat. -> 02-census/batches/bNNN.txt, 02-census/slots.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, string, re
from pathlib import Path
from cards_v2 import CLASS, W
DATA = SAMPLE_DATA; C = CENSUS
NEW_PER_BATCH, REF_PER_BATCH, OVERLAP = 90, 10, 0.20
rnd = random.Random(20261130_2133)
frame = json.load(open(FRAME))
sample = json.load(open(DATA / 'sample.json'))
done = {s['id'] for s in sample}
anchors = {l.split('\t')[0] for l in open(DATA / 'anchors.tsv')}
refs = [s for s in sample if s['card'] not in anchors]
new = [i for i in frame if i['id'] not in done]
rnd.shuffle(new)
twice = set(i['id'] for i in rnd.sample(new, round(OVERLAP * len(new))))
first = list(new); second = [i for i in new if i['id'] in twice]
rnd.shuffle(second)
nb = -(-(len(first) + len(second)) // NEW_PER_BATCH)
# first copies fill the batches in order, second copies are placed in the batch half the census away
batches = [[] for _ in range(nb)]
for k, it in enumerate(first): batches[k // NEW_PER_BATCH].append(it)
pos = {it['id']: k // NEW_PER_BATCH for k, it in enumerate(first)}
order = sorted(range(nb), key=lambda b: len(batches[b]))
for it in second:
    cands = sorted(range(nb), key=lambda b: (len(batches[b]), -abs(b - pos[it['id']])))
    b = next(b for b in cands if b != pos[it['id']] and abs(b - pos[it['id']]) >= 10 and it not in batches[b])
    batches[b].append(it)
def card_text(it, cid):
    base = it['base'] if it['kind'] == 'derivative' else [re.sub(r'^\S+ ', '', b) for b in it['base']]
    tag = f"имя: {CLASS.get(W[it['id']]['speech'], 'прочее')}" if it['proper'] else it['kind'][:4]
    t = f"{cid} [{tag}] «{it['gloss']}» ⟵ " + ' + '.join(base)
    if it.get('family'): t += '  | гнездо: ' + '; '.join(f'«{g}»' for g in it['family'])
    return t
used = set()
def new_id():
    while True:
        x = ''.join(rnd.choice(string.ascii_uppercase + string.digits) for _ in range(5))
        if x not in used and not x.startswith('C'): used.add(x); return x
slots = {}
ref_cycle = []
for b, items in enumerate(batches):
    if len(ref_cycle) < REF_PER_BATCH: ref_cycle += rnd.sample(refs, len(refs))
    chosen = [ref_cycle.pop() for _ in range(REF_PER_BATCH)]
    lines = []
    for it in items:
        cid = new_id(); slots[cid] = dict(batch=b + 1, id=it['id'], ref=None); lines.append(card_text(it, cid))
    for s in chosen:
        cid = new_id(); slots[cid] = dict(batch=b + 1, id=s['id'], ref=s['card']); lines.append(card_text(s, cid))
    rnd.shuffle(lines)
    open(C / 'batches' / f'b{b+1:03d}.txt', 'w').write('\n'.join(lines) + '\n')
json.dump(slots, open(C / 'slots.json', 'w'))
print('new words', len(new), 'twice', len(twice), 'batches', nb, 'slots', len(slots),
      'sizes', min(len(x) for x in batches), max(len(x) for x in batches))
