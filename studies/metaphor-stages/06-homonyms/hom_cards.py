"""Homonym cards, blind to language, stage and form: two glosses, the kind of each entry and the gloss of its root
when Eldamo gives one; for unlinked roots, «раньше → позже». Root and primitive word of one form in one language
are left out (a root and its own primitive). -> 06-homonyms/items.json, 06-homonyms/ref_cards.txt (first 60)"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from pathlib import Path
H = HOM
K = {'word': 'слово', 'root': 'корень', 'name': 'имя'}
def side(x): return f"«{x['gloss']}»" + (f" (от √«{x['rootgloss']}»)" if x['rootgloss'] else '')
if __name__ == '__main__':
    P = [p for p in json.load(open(H / 'frame.json')) if not (p['type'] == 'same' and {p['a']['kind'], p['b']['kind']} == {'root', 'word'})]
    rnd = random.Random(20261201_1115); rnd.shuffle(P)
    for k, p in enumerate(P, 1):
        p['card'] = f'H{k:04d}'
        if p['type'] == 'roots': p['text'] = f"{p['card']} [корень, раньше → позже] {side(p['a'])} → {side(p['b'])}"
        else: p['text'] = f"{p['card']} [{K[p['a']['kind']]} ~ {K[p['b']['kind']]}] {side(p['a'])} ~ {side(p['b'])}"
    json.dump(P, open(H / 'items.json', 'w'), ensure_ascii=False)
    (H / 'ref_cards.txt').write_text('\n'.join(p['text'] for p in P[:60]) + '\n'); print(len(P))
