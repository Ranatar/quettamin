"""Drift cards: all changed pairs and a 10% sample of near pairs, blind to stage: «earlier» → «later» and the kind
of entry only. -> 03-drift/items.json (with the hidden key), 03-drift/pilot.txt (first 60 changed)"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from pathlib import Path
D = DRIFT
CLASS = {'masc-name': 'человек', 'fem-name': 'человек', 'place-name': 'место', 'collective-name': 'народ', 'family-name': 'народ'}
rnd = random.Random(20261130_2301)
P = json.load(open(D / 'pairs.json'))
changed = [p for p in P if not p['near']]; near = [p for p in P if p['near']]
items = changed + rnd.sample(near, round(0.10 * len(near)))
rnd.shuffle(items)
for k, p in enumerate(items):
    p['card'] = f'D{k+1:04d}'
    lt = p['late']; kind = {'root': 'корень', 'word': 'слово'}.get(lt['kind']) or f"имя: {CLASS.get(lt['speech'], 'прочее')}"
    p['text'] = f"{p['card']} [{kind}] раньше «{p['early']['gloss']}» → позже «{lt['gloss']}»"
json.dump(items, open(D / 'items.json', 'w'), ensure_ascii=False)
pilot = [p for p in items if not p['near']][:60]
open(D / 'pilot.txt', 'w').write('\n'.join(p['text'] for p in pilot) + '\n')
print(len(items), len(changed), len(items) - len(changed))
