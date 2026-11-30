"""Root type: every distinct gloss of a root in the root pairs of drift/pairs.json, blind to stage and form.
-> roottype/items.json ({card, gloss}), roottype/ref_cards.txt (100 for my reference: 40 anchors + 60 calibration)"""
import json, random
from pathlib import Path
HERE = Path(__file__).resolve().parent; R = HERE / 'roottype'
if __name__ == '__main__':
    P = [p for p in json.load(open(HERE / 'drift' / 'pairs.json')) if p['late']['kind'] == 'root']
    gl = sorted({p[s]['gloss'] for p in P for s in ('early', 'late')})
    rnd = random.Random(20261130_2330); rnd.shuffle(gl)
    items = [{'card': f'R{k+1:04d}', 'gloss': g} for k, g in enumerate(gl)]
    json.dump(items, open(R / 'items.json', 'w'), ensure_ascii=False)
    (R / 'ref_cards.txt').write_text('\n'.join(f"{i['card']} «{i['gloss']}»" for i in items[:100]) + '\n')
    print(len(items))
