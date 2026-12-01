"""Blind cards of scheme v2: as in v1, but a name shows the class of what it names."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, pickle, re
from pathlib import Path
DATA = SAMPLE_DATA
W, cats = pickle.load(open(WORDS, 'rb'))
CLASS = {'masc-name': 'человек', 'fem-name': 'человек', 'place-name': 'место', 'collective-name': 'народ', 'family-name': 'народ'}
def card(s):
    base = s['base'] if s['kind'] == 'derivative' else [re.sub(r'^\S+ ', '', b) for b in s['base']]
    tag = f"имя: {CLASS.get(W[s['id']]['speech'], 'прочее')}" if s['proper'] else s['kind'][:4]
    t = f"{s['card']} [{tag}] «{s['gloss']}» ⟵ " + ' + '.join(base)
    if s.get('family'): t += '  | гнездо: ' + '; '.join(f'«{g}»' for g in s['family'])
    return t
if __name__ == '__main__':
    S = json.load(open(DATA / 'sample.json'))
    open(DATA / 'cards_v2.txt', 'w').write('\n'.join(card(s) for s in S) + '\n')
    print(len(S))
