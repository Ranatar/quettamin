"""Neo batches (scheme v2, as the census): every coined / re-etymologized neo word and the Tolkien «from a word»
baseline once, 20% twice; per batch 80 of them, 10 bridge cards (late Tolkien words of the census, already
annotated, to see whether these annotators score Tolkien as the census did) and 10 hidden reference cards of
01-sample/data/ann_v2.tsv. Nothing on a card tells neo from Tolkien. -> 05-neo/batches/bNN.txt, 05-neo/slots.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random, string, re
from collections import defaultdict
from pathlib import Path
from cards_v2 import CLASS, W
DATA = SAMPLE_DATA; N = NEO
NEW, BRIDGE, REF = 80, 10, 10
NEOMARK = re.compile(r'⚠️|\[[^\]]*(?:Q|S|N|✶|√)\.?\]|†')
def tidy(g): return re.sub(r'\s+', ' ', NEOMARK.sub('', g)).strip(' ,;')
def card_text(it, cid):
    if it['kind'] == 'derivative': base = it['base']
    else: base = [tidy(re.sub(r'^\S+ ', '', b)) for b in it['base']]
    tag = f"имя: {CLASS.get(it.get('speech') or W.get(it['id'], {}).get('speech'), 'прочее')}" if it['proper'] else \
        {'compound': 'comp', 'derivative': 'deri', 'fromword': 'от слова'}[it['kind']]
    t = f"{cid} [{tag}] «{tidy(it['gloss'])}» ⟵ " + ' + '.join(tidy(b) for b in base)
    if it.get('family'): t += '  | гнездо: ' + '; '.join(f'«{tidy(g)}»' for g in it['family'])
    return t
if __name__ == '__main__':
    rnd = random.Random(20261201_1010)
    F = [i for i in json.load(open(N / 'frame.json')) if i['type'] in ('coined', 'reetym', 'tolkien')]
    census = json.load(open(FRAME)); final = {i['id']: i for i in json.load(open(CENSUS / 'final.json'))}
    fam = defaultdict(list)
    for i in census:
        if i['st'] == 'L' and i['kind'] == 'derivative': fam[i['root']].append(i['gloss'])
    for i in F:
        if i['kind'] == 'derivative': fam[i['root']].append(i['gloss'])
    for i in F:
        if i['kind'] == 'derivative': i['family'] = [g for g in fam[i['root']] if g != i['gloss']][:7]
    for k, i in enumerate(F): i['key'] = f"{i['type']}:{i['id']}"
    rnd.shuffle(F)
    twice = {i['key'] for i in rnd.sample(F, round(0.2 * len(F)))}
    first = list(F); second = [i for i in F if i['key'] in twice]; rnd.shuffle(second)
    nb = -(-(len(first) + len(second)) // NEW)
    B = [[] for _ in range(nb)]
    for k, it in enumerate(first): B[k % nb].append(it)
    pos = {it['key']: k % nb for k, it in enumerate(first)}
    for it in second:
        b = min((b for b in range(nb) if b != pos[it['key']] and abs(b - pos[it['key']]) >= 5), key=lambda b: len(B[b])); B[b].append(it)
    sample = json.load(open(DATA / 'sample.json')); anchors = {l.split('\t')[0] for l in open(DATA / 'anchors.tsv')}
    refs = [s for s in sample if s['card'] not in anchors]
    bridge_pool = [i for i in census if i['st'] == 'L' and i['id'] in final and final[i['id']]['leap'] != 'e']; rnd.shuffle(bridge_pool)
    used, slots = set(), {}
    def nid():
        while True:
            x = ''.join(rnd.choice(string.ascii_uppercase + string.digits) for _ in range(5))
            if x not in used: used.add(x); return x
    (N / 'batches').mkdir(exist_ok=True); (N / 'out').mkdir(exist_ok=True)
    for b, items in enumerate(B, 1):
        lines = []
        for it in items: c = nid(); slots[c] = dict(batch=b, key=it['key'], id=it['id'], role='new'); lines.append(card_text(it, c))
        for it in bridge_pool[(b - 1) * BRIDGE: b * BRIDGE]: c = nid(); slots[c] = dict(batch=b, key='bridge:' + it['id'], id=it['id'], role='bridge'); lines.append(card_text(it, c))
        for s in rnd.sample(refs, REF): c = nid(); slots[c] = dict(batch=b, key='ref:' + s['card'], id=s['id'], ref=s['card'], role='ref'); lines.append(card_text(s, c))
        rnd.shuffle(lines); (N / 'batches' / f'b{b:02d}.txt').write_text('\n'.join(lines) + '\n')
    json.dump(slots, open(N / 'slots.json', 'w'))
    print(nb, 'партий;', len(F), 'карточек нео и базы,', len(twice), 'дважды; мостов', nb * BRIDGE, '; размеры', min(map(len, B)), max(map(len, B)))
