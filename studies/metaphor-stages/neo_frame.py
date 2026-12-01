"""Neo frame (Eldamo 0.8.14, ᴺQ. and ᴺS.):
- coined neologisms (mark «!») that are compounds of glossed elements or derivatives of a glossed root;
- neologized words (Tolkien's word adapted to the late system: marks «^» or none, a precursor nested inside) whose
  etymology changed (none of the neo bases shares a nest with the precursor's bases) or whose gloss changed (no
  content word shared with the precursor's gloss). Words with only phonetic changes are left out.
-> neo/frame.json"""
import json, lzma, re, xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from pathlib import Path
from drift_frame import stage, toks, clean, SKIP
HERE = Path(__file__).resolve().parent
root = ET.parse(lzma.open(HERE.parents[1] / 'source' / 'eldamo-data-0.8.14.xml.xz')).getroot()
byid, byLV, parent = {}, defaultdict(list), {}
for w in root.iter('word'):
    byid[w.get('page-id')] = w; byLV[(w.get('l'), w.get('v'))].append(w)
    for c in w.findall('word'): parent[c.get('page-id')] = w.get('page-id')
def top(i): return top(parent[i]) if i in parent else i
isroot = lambda w: (w.get('speech') or '').startswith('root')
def res(x): return byLV.get((x.get('l'), x.get('v')), [])[:1]
def find_root(w, d=0):
    if d > 5: return None
    for x in w.findall('deriv'):
        for c in res(x):
            if isroot(c): return c
            r = find_root(c, d + 1)
            if r is not None: return r
    return None
def base(w):
    els = [c for x in w.findall('element') for c in res(x) if c.get('gloss')]
    els = list({c.get('page-id'): c for c in els}.values())
    r = find_root(w)
    return els, r
def desc(c): return f"{c.get('v')} «{clean(c.get('gloss') or '')}»"
def proper(w): return (w.get('v') or '')[:1].isupper() or (w.get('speech') or '').endswith('-name')
NAMES = {'nq': 'ᴺQ.', 'ns': 'ᴺS.'}
if __name__ == '__main__':
    items = []; skipped = Counter()
    for w in root.iter('word'):
        if w.get('l') not in ('nq', 'ns') or (w.get('speech') or '') in SKIP | {'?'}: continue
        g = clean(w.get('gloss') or '')
        if not g or 'unglossed' in g or g == '‽': continue
        mark = w.get('mark'); els, r = base(w)
        it = dict(id=w.get('page-id'), l=w.get('l'), v=w.get('v'), gloss=g, mark=mark or '', created=w.get('created') or '',
                  version=w.get('neo-version') or '', cat=w.get('cat') or '', proper=proper(w), speech=w.get('speech') or '')
        kind = 'compound' if len(els) >= 2 else ('derivative' if r is not None and r.get('gloss') and 'unglossed' not in r.get('gloss') else
                                                 'fromword' if len(els) == 1 and 'unglossed' not in els[0].get('gloss') else None)
        nb = ([desc(e) for e in els] if kind in ('compound', 'fromword') else [f"√ «{clean(r.get('gloss') or '')}»"]) if kind else None
        prec = [c for c in w.findall('word') if stage(c.get('l')) in 'EML' and c.get('gloss') and 'unglossed' not in c.get('gloss')]
        if mark == '!' or not prec:
            if mark != '!': skipped['без предшественника'] += 1; continue
            if not kind: skipped['сочинённое без основы'] += 1; continue
            items.append(it | dict(type='coined', kind=kind, base=nb, root=r.get('page-id') if kind == 'derivative' else None)); continue
        p = max(prec, key=lambda c: 'EML'.index(stage(c.get('l'))))
        pels, pr = base(p)
        tb = {top(e.get('page-id')) for e in pels} | ({top(pr.get('page-id'))} if pr is not None else set())
        b = els if len(els) >= 2 else ([r] if r is not None else [])
        nbt = {top(e.get('page-id')) for e in b}
        etym = bool(b) and not (nbt & tb) and kind is not None
        pg = clean(p.get('gloss')); first = lambda s: re.split(r'[;,]', s)[0]
        gl = not (toks(first(g)) & toks(pg)) or not (toks(first(pg)) & toks(g))
        if not (etym or gl): skipped['только фонетика'] += 1; continue
        pinfo = dict(pid=p.get('page-id'), pl=p.get('l'), pv=p.get('v'), pgloss=clean(p.get('gloss')),
                     pbase=[desc(e) for e in pels] if len(pels) >= 2 else ([f"√ «{clean(pr.get('gloss') or '')}»"] if pr is not None else []))
        if etym: items.append(it | pinfo | dict(type='reetym', kind=kind, base=nb, glosschange=gl, root=r.get('page-id') if kind == 'derivative' else None))
        if gl: items.append(it | pinfo | dict(type='regloss', kind='drift', base=None, etymchange=etym))
    # Tolkien's late words formed from one word (the census has no such stratum): a baseline for 'fromword'
    import random
    tl = []
    for w in root.iter('word'):
        if w.get('l') not in ('q', 's') or (w.get('speech') or '') in SKIP | {'?'} or isroot(w): continue
        g = clean(w.get('gloss') or ''); els, r = base(w)
        if g and 'unglossed' not in g and len(els) == 1 and r is None and 'unglossed' not in els[0].get('gloss'):
            tl.append(dict(id=w.get('page-id'), l=w.get('l'), v=w.get('v'), gloss=g, mark='', created='Tolkien', version='', cat=w.get('cat') or '',
                           proper=proper(w), speech=w.get('speech') or '', type='tolkien', kind='fromword', base=[desc(els[0])]))
    random.Random(5).shuffle(tl); items += tl[:300]; print('толкиновских «от слова»:', len(tl))
    json.dump(items, open(HERE / 'neo' / 'frame.json', 'w'), ensure_ascii=False)
    print(len(items), Counter((i['type'], i['kind']) for i in items), dict(skipped))
    print(Counter(i['created'].split(',')[0] for i in items if i['type'] == 'coined').most_common(12))
