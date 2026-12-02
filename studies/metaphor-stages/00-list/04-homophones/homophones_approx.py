"""An approximation of the first homophones' cut (its generator was not kept): same language among Q., ᴹQ., ᴱQ.,
S., N., G., consonants alike (vowels aside), at most two differing spans and a likeness of 0.6, roots on both sides
and none shared, no word shared by the glosses. It gives 1043 of the 1216 pairs of batches/homophones.txt; here it
serves 10-check, which compares the same cut on two graphs.
python3 04-homophones/homophones_approx.py > /tmp/homophones.txt"""
import sys, re, collections, itertools, difflib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, words, fold

g = Graph()
STRICT = {'deriv', 'element', 'combine', 'merged', 'filed', 'rootderiv'}
up = collections.defaultdict(set)
for e in g.E:
    if g.R[e[2]] in STRICT:
        up[e[1]].add(e[0])
memo = {}
def anc(i):
    if i not in memo:
        s, todo = {i}, [i]
        while todo:
            for y in up[todo.pop()]:
                if y not in s:
                    s.add(y); todo.append(y)
        memo[i] = s
    return memo[i]
roots = lambda i: {x for x in anc(i) if g.N[x]['k'] == 'root'}
plain = lambda f: re.sub(r'[^a-zþðŋ]', '', re.sub(r'\([^)]*\)', '', re.sub(r'[¹²³⁴⁵]', '', fold(f))))
by = collections.defaultdict(list)
for i, n in enumerate(g.N):
    if n['k'] == 'word' and n['l'] in {'mq', 'eq', 'q', 'g', 'n', 's'} and n.get('g') and n['f'] and not n['f'].startswith('-'):
        f = plain(n['f'])
        if len(f) >= 2:
            by[(n['l'], re.sub('[aeiouy]', '', f))].append(i)
for k, L in by.items():
    for a, b in itertools.combinations(L, 2):
        fa, fb = plain(g.N[a]['f']), plain(g.N[b]['f'])
        sm = difflib.SequenceMatcher(None, fa, fb)
        if len([o for o in sm.get_opcodes() if o[0] != 'equal']) > 2 or sm.ratio() < 0.6:
            continue
        ra, rb = roots(a), roots(b)
        if not ra or not rb or ra & rb:
            continue
        A, B = words(g.N[a]['g']), words(g.N[b]['g'])
        if not A or not B or A & B:
            continue
        print(f"{g.lab(a)}  ~  {g.lab(b)}")
