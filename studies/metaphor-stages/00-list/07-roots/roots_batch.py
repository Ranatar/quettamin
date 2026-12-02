"""Near-homophone roots: two roots of one conception (language code), forms equal or alike but for vowels, not
linked in Eldamo, nothing shared by their glosses -> batches/homophones_roots.txt (graph and list of 1e917a0).
python3 07-roots/roots_batch.py > /tmp/homophones_roots.txt"""
import sys, re, collections, itertools, difflib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, words, fold, listed

g = Graph('1e917a0')
usedsets = {frozenset(e['ids']) for e in listed('1e917a0')}
LINK = {'combine', 'merged', 'filed', 'see', 'deriv', 'rootderiv', 'instead', 'cognate', 'cognates', 'deprecated'}
link = set()
for e in g.E:
    if g.R[e[2]] in LINK:
        link.add((e[0], e[1])); link.add((e[1], e[0]))
plain = lambda f: re.sub(r'[^a-zþðŋƷʒχ]', '', fold(f).replace('ʒ', 'g'))
base = lambda f: re.sub(r'[¹²³⁴⁵]', '', f)
sk = lambda f: re.sub('[aeiouy]', '', f)
by = collections.defaultdict(list)
for i, n in enumerate(g.N):
    if n['k'] == 'root' and n.get('g') and '?' not in n['g'][:2]:
        by[n['l']].append(i)
for l, L in by.items():
    for a, b in itertools.combinations(L, 2):
        if (a, b) in link:
            continue
        fa, fb = plain(base(g.N[a]['f'])), plain(base(g.N[b]['f']))
        if min(len(fa), len(fb)) < 2:
            continue
        if not (fa == fb or (sk(fa) == sk(fb) and difflib.SequenceMatcher(None, fa, fb).ratio() >= 0.6)):
            continue
        A, B = words(g.N[a]['g']), words(g.N[b]['g'])
        if not A or not B or A & B or frozenset((g.IDS[a], g.IDS[b])) in usedsets:
            continue
        print(f"{g.lab(a)}  ~  {g.lab(b)}")
