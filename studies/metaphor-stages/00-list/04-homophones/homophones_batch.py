"""Near-homophones of the first pass -> batches/homophones.txt: words of one language (Q., ᴹQ., ᴱQ., S., N., G.;
not names or words outside the lists), whose forms are alike but for the vowels at the end and the accents (folded:
no accents, superscripts, brackets or hyphens; qu → q, c → k; the form without its final vowels is the key, three
letters at least), both with roots and none shared (ancestors by deriv, element, combine, merged, filed, rootderiv),
no word shared by the glosses.

Rebuilt from the part of the original kept in the log of the conversation (the grouping and the folding are
the original's; the end of the script was cut off): it gives all 1216 pairs of the batch and 6 more (ála ~ ala-,
dîr¹ ~ dîr², vanya ~ vanya- …), which the original's lost tail must have left out.
python3 04-homophones/homophones_batch.py > /tmp/homophones.txt"""
import sys, re, collections, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph

g = Graph()
N, E, R, IDS = g.N, g.E, g.R, g.IDS
inE = collections.defaultdict(list)
STRICT = {R.index(x) for x in ('deriv', 'element', 'combine', 'merged', 'filed', 'rootderiv')}
for e in E:
    if e[2] in STRICT:
        inE[e[1]].append(e[0])
anc = {}
def A(i):
    if i not in anc:
        s, t = {i}, [i]
        while t:
            for y in inE[t.pop()]:
                if y not in s:
                    s.add(y); t.append(y)
        anc[i] = s
    return anc[i]
def fold(s):
    s = unicodedata.normalize('NFD', s or '')
    s = ''.join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r'[¹²³⁴⁵⁶⁷⁸⁹⁰()\-]', '', s).lower().replace('qu', 'q').replace('c', 'k')
    return re.sub(r'[^a-zþðŋ]', '', s)
STOP = set('the of to in on for with by from as at or and be lit thing one that which make cause made not'.split())
gw = lambda gl: {x[:5] for x in re.findall('[a-z]+', (gl or '').lower()) if len(x) > 2 and x not in STOP}
LANGS = ('q', 's', 'mq', 'n', 'eq', 'g')
by = collections.defaultdict(list)
for i, x in enumerate(N):
    if x['l'] in LANGS and x['k'] == 'word' and x.get('g') and x.get('x') not in ('o', 'n'):
        f = fold(x['f'])
        if len(f) >= 3:
            by[(x['l'], f.rstrip('aeiouy'))].append(i)
roots = lambda i: {r for r in A(i) if N[r]['k'] == 'root'}
for k, ids in by.items():
    for a in range(len(ids)):
        for b in range(a + 1, len(ids)):
            i, j = ids[a], ids[b]
            ri, rj = roots(i), roots(j)
            if not ri or not rj or ri & rj or gw(N[i]['g']) & gw(N[j]['g']):
                continue
            print(f"{g.lab(i)}  ~  {g.lab(j)}")
