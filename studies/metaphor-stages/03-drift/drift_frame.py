"""Drift frame: every pair of a word and its nearest precursor in another conceptual stage (Eldamo nests a word's
precursors inside it). Neo-words, phrases and grammar entries are left out; roots are kept as their own stratum.
A pair whose glosses share no content word is a candidate change; the rest are near pairs.
-> 03-drift/pairs.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, lzma, re, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from text import stage, toks, clean, SKIP
root = ET.parse(lzma.open(SOURCE_XML)).getroot()
def info(w):
    sp = w.get('speech') or ''
    return dict(id=w.get('page-id'), l=w.get('l'), v=w.get('v'), st=stage(w.get('l')), gloss=clean(w.get('gloss') or ''), speech=sp,
                kind='root' if sp.startswith('root') else ('name' if w.get('v', '')[:1].isupper() or sp.endswith('-name') else 'word'))
pairs = []
def ok(i): return i['id'] and i['gloss'] and 'unglossed' not in i['gloss'] and i['st'] != 'N' and i['speech'] not in SKIP
def walk(el, nearest):
    # nearest: for each stage, the nearest enclosing word of that stage (the later concept of this word)
    for w in el.findall('word'):
        i = info(w)
        if ok(i):
            later = [nearest[s] for s in nearest if s != i['st'] and nearest[s] and 'EML'.index(s) > 'EML'.index(i['st'])]
            if later:
                # the nearest later stage: the latest-but-closest, i.e. the enclosing word of the next stage up
                nxt = min(later, key=lambda j: 'EML'.index(j['st']))
                pairs.append(dict(early=i, late=nxt))
        nn = dict(nearest)
        if ok(i): nn[i['st']] = i
        walk(w, nn)
walk(root, {'E': None, 'M': None, 'L': None})
seen = set(); P = []
for p in pairs:
    k = (p['early']['id'], p['late']['id'])
    if k in seen: continue
    seen.add(k)
    p['near'] = bool(toks(p['early']['gloss']) & toks(p['late']['gloss']))
    p['step'] = p['early']['st'] + p['late']['st']
    P.append(p)
json.dump(P, open(DRIFT / 'pairs.json', 'w'), ensure_ascii=False)
c = Counter((p['step'], p['late']['kind'], p['near']) for p in P)
for k in sorted(c): print(k, c[k])
print(len(P), 'changed', sum(not p['near'] for p in P))
