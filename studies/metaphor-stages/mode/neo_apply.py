"""Accepted / to-check neo candidates -> quettamar data/unexpected.json, at the end of their sections; coiners' names
in one spelling; a to-check decision always goes to 'check'. -> mode/neo/added.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, glob, re
import xml.etree.ElementTree as ET
from pathlib import Path
C = MODE / 'neo'; Q = QUETTAMAR / 'data'
NAMES = [(r'Луин[ъйи]?[еэ]лл[еэ]|Луиниэлле', 'Луиньелле'), (r'\bСтрак', 'Штрак'), (r'Ракуна', 'Ракуна')]
if __name__ == '__main__':
    R = [json.loads(l) for f in sorted(glob.glob(str(C / 'out' / '*.jsonl'))) for l in open(f) if l.strip()]
    new = []
    for r in R:
        if r['decision'] == 'отклонить': continue
        ru = r['ru']
        for a, b in NAMES: ru = re.sub(a, b, ru)
        new.append({'kind': 'check' if r['decision'] == 'в проверку' else r['kind'], 'ids': r['ids'], 'ru': ru, 'en': r['en'], 'cand': r['cand']})
    pages = {w.get('page-id') for w in ET.parse(__import__('lzma').open(SOURCE_XML)).getroot().iter('word')}
    assert not [(e['cand'], i) for e in new for i in e['ids'] if i not in pages]
    U = json.load(open(Q / 'unexpected.json')); E = U['entries']
    assert not ({(e['kind'], tuple(e['ids'])) for e in E} & {(e['kind'], tuple(e['ids'])) for e in new})
    out = []
    for k in ['shift', 'drift', 'named', 'converge', 'homophone', 'check']:
        out += [e for e in E if e['kind'] == k] + [{x: e[x] for x in ('kind', 'ids', 'ru', 'en')} for e in new if e['kind'] == k]
    assert len(out) == len(E) + len(new)
    U['entries'] = out; json.dump(U, open(Q / 'unexpected.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(new, open(C / 'added.json', 'w'), ensure_ascii=False, indent=1)
    from collections import Counter; print(len(E), '+', len(new), '=', len(out), Counter(e['kind'] for e in new))
