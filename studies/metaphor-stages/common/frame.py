"""Sampling frame: every non-neo Eldamo word that is a derivative of a root or a compound of resolved elements."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import pickle, re, random, json
from pathlib import Path
from collections import defaultdict, Counter
W, cats = pickle.load(open(WORDS, 'rb'))
byLV = defaultdict(list)
for w in W.values(): byLV[(w['l'], w['v'])].append(w)
PRIM = {'E': ['ep', 'eq', 'g'], 'M': ['mp', 'on', 'mq', 'n'], 'L': ['p', 'aq', 'os', 'q', 's']}
isroot = lambda w: w['speech'].startswith('root')
SKIP_SPEECH = {'suf', 'pref', 'grammar', 'phoneme', 'phonetics', 'phonetic-rule', 'infix', 'particle', 'pron', 'article', 'phrase', 'text', 'phonetic-rule', 'phonetic-group', 'cardinal', 'ordinal', 'fraction', '?'}
def resolve(w, l, v):
    if l == '?': return [c for p in PRIM.get(w['st'], []) for c in byLV.get((p, v), [])]
    return byLV.get((l, v), [])
def find_root(w, d=0):
    if d > 5: return None
    for (l, v) in sorted(w['D']):
        for c in resolve(w, l, v):
            if isroot(c): return c
            r = find_root(c, d + 1)
            if r: return r
    return None
def clean(g):  # strip the literal rendering and the neo marks so that the card does not reveal the image
    g = re.split(r',?\s*\*?\(lit\.\)', g)[0]
    return g.strip(' ,;')
def cell(w):
    r = set(w['refs']); st = w['st']
    if st == 'E':
        for name, keys in [('PME', {'PME'}), ('LT/PE13-16', {'LT1', 'LT2', 'LT1A', 'LT2A', 'PE13', 'PE14', 'PE15', 'PE16', 'GG', 'MC'}),
                           ('QL', {'QL', 'PE12'}), ('GL', {'GL', 'PE11'})]:
            if r & keys: return name
    if st == 'M':
        if r & {'Ety', 'EtyAC'}: return 'Ety'
        return 'M-прочее'
    if st == 'L':
        if r & {'LotR', 'SA', 'UT', 'S', 'RGEO', 'Let', 'LotRI', 'UTI', 'SI'}: return 'LotR/S/UT'
        if r & {'WJ', 'MR', 'PM', 'NM', 'VT39', 'VT41', 'VT47', 'VT48', 'VT49', 'WJI', 'MRI', 'PMI'}: return 'поздние эссе'
        if 'PE17' in r: return 'WPP'
        return 'L-прочее'
    return None
roots_family = defaultdict(list)
items = []
for w in W.values():
    if w['st'] not in 'EML' or isroot(w) or w['l'] in ('p', 'mp', 'ep', 'aq', 'maq', 'os', 'on', 'at') : continue
    if w['speech'] in SKIP_SPEECH or not w['gloss'] or 'unglossed' in w['gloss']: continue
    els = []
    for (l, v) in sorted(w['E']):
        c = resolve(w, w['l'] if l == '?' else l, v) or resolve(w, '?', v)
        if c and c[0]['gloss'] and c[0]['id'] not in {e['id'] for e in els}: els.append(c[0])
    root = find_root(w)
    kind = 'compound' if len(els) >= 2 else ('derivative' if root and root['gloss'] and 'unglossed' not in root['gloss'] else None)
    if not kind: continue
    c = cell(w)
    if not c: continue
    proper = w['v'][:1].isupper() or w['speech'] in ('place-name', 'masc-name', 'fem-name', 'proper-name', 'collective-name', 'family-name')
    it = dict(id=w['id'], l=w['l'], v=w['v'], st=w['st'], cell=c, kind=kind, proper=proper,
              gloss=clean(w['gloss']), fullgloss=w['gloss'], cat=w.get('cat'),
              notes=bool(w['notes']), lit=bool(re.search(r'(?<!\*)\(lit\.\)', w['gloss'])), slit='*(lit.)' in w['gloss'])
    if kind == 'compound':
        it['base'] = [f"{e['v']} «{clean(e['gloss'])}»" for e in els]
    else:
        it['root'] = root['id']; it['base'] = [f"√ «{root['gloss']}»"]
        roots_family[root['id']].append(w)
    items.append(it)
for it in items:
    if it['kind'] == 'derivative':
        sib = [x for x in roots_family[it['root']] if x['id'] != it['id'] and x['st'] == it['st']]
        it['family'] = [clean(x['gloss']) for x in sib[:7]]
json.dump(items, open(FRAME, 'w'), ensure_ascii=False)
c = Counter((i['st'], i['cell'], i['proper'], i['notes']) for i in items)
for k in sorted(c): print(k, c[k])
print(len(items), Counter(i['kind'] for i in items))
