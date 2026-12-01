"""Homonym frame (Eldamo 0.8.14, Tolkien's languages, no neo):
- same: pairs of entries of one language with the same form (superscripts, accents and punctuation ignored, at
  least 2 letters) whose glosses share no content word, neither entry nested in the other;
- roots: roots with no precursor or successor in another stage, paired with a root of the same form in another
  stage (linked or not) — an unrecorded continuation or a homonym.
-> 06-homonyms/frame.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, re, unicodedata
from collections import defaultdict, Counter
from pathlib import Path
from text import stage, toks, clean
from eldamo import root, byid, parent, find_root, isroot
H = HOM
SKIP = {'phrase', 'text', 'grammar', 'phoneme', 'phonetics', 'phonetic-rule', 'phonetic-group', 'suf', 'pref', 'infix'}
def norm(v):
    v = re.sub(r'[¹²³⁴⁵⁶⁷⁸⁹⁰]', '', v or ''); v = unicodedata.normalize('NFD', v)
    return re.sub(r'[^a-zþðŋ]', '', ''.join(c for c in v if not unicodedata.combining(c)).lower())
def ancestors(i):
    out = set()
    while i in parent: i = parent[i]; out.add(i)
    return out
def rootgloss(w):
    r = find_root(w)
    return clean(r.get('gloss') or '') if r is not None and r.get('gloss') else ''
def info(w):
    sp = w.get('speech') or ''
    return dict(id=w.get('page-id'), l=w.get('l'), v=w.get('v'), st=stage(w.get('l')), gloss=clean(w.get('gloss') or ''), speech=sp,
                kind='root' if sp.startswith('root') else ('name' if (w.get('v') or '')[:1].isupper() or sp.endswith('-name') else 'word'),
                rootgloss='' if sp.startswith('root') else rootgloss(w))
if __name__ == '__main__':
    g = defaultdict(list)
    for w in root.iter('word'):
        sp = w.get('speech') or ''
        if stage(w.get('l')) == 'N' or sp in SKIP or not w.get('gloss') or 'unglossed' in w.get('gloss') or len(norm(w.get('v'))) < 2: continue
        g[(w.get('l'), norm(w.get('v')))].append(w)
    pairs = []
    for (l, f), ws in g.items():
        for a in range(len(ws)):
            for b in range(a + 1, len(ws)):
                x, y = ws[a], ws[b]
                if x.get('page-id') in ancestors(y.get('page-id')) or y.get('page-id') in ancestors(x.get('page-id')): continue
                if toks(clean(x.get('gloss'))) & toks(clean(y.get('gloss'))): continue
                pairs.append(dict(type='same', a=info(x), b=info(y)))
    roots = [w for w in root.iter('word') if (w.get('speech') or '').startswith('root') and stage(w.get('l')) in 'EML' and w.get('gloss')]
    linked = set(parent) | set(parent.values()); byf = defaultdict(list)
    for w in roots: byf[norm(w.get('v'))].append(w)
    seen = set()
    for w in roots:
        if w.get('page-id') in linked: continue
        for o in byf[norm(w.get('v'))]:
            if stage(o.get('l')) == stage(w.get('l')): continue
            key = tuple(sorted((w.get('page-id'), o.get('page-id'))))
            if key in seen: continue
            seen.add(key); e, l = sorted((w, o), key=lambda z: 'EML'.index(stage(z.get('l'))))
            pairs.append(dict(type='roots', a=info(e), b=info(l)))
    json.dump(pairs, open(H / 'frame.json', 'w'), ensure_ascii=False)
    print(Counter(p['type'] for p in pairs), Counter(p['a']['st'] for p in pairs if p['type'] == 'same'),
          Counter(p['a']['kind'] + '/' + p['b']['kind'] for p in pairs if p['type'] == 'same').most_common(5))
