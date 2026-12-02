"""Second pass: the candidates whose glosses share a word, yet mostly differ (graph.soft: at most a third of the
words shared, two words outside the overlap) -> batches/nests2.txt, compounds2.txt (halves compounds2a/b),
homophones2.txt (06-partial, graph and list of 1d821f0) and shift2.txt (graph and list of f9e8103).
What the list already held, and what the first pass had (no shared word), is left out.
python3 06-partial/partial_batches.py OUTDIR"""
import sys, re, json, collections, itertools, difflib, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, words, soft, fold, listed

out = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
out.mkdir(parents=True, exist_ok=True)
FIRST = Path(__file__).resolve().parents[1]
ids_of = lambda l: re.findall(r'\[(\d+)\]', l)

# --- nests
g = Graph('1d821f0')
grp = collections.defaultdict(list)
for e in g.E:
    if g.R[e[2]] in ('combine', 'merged', 'filed'):
        grp[e[1]].append(e[0])
old = set(re.findall(r'\[(\d+)\] ⟵', (FIRST / '05-nests' / 'batches' / 'nests.txt').read_text()))
lines = []
for t, fs in grp.items():
    if g.IDS[t] in old:
        continue
    tw = words(g.N[t].get('g'))
    fs = [f for f in fs if g.N[f].get('g')]
    if not tw or not fs:
        continue
    if any(words(g.N[f]['g']) and not (words(g.N[f]['g']) & tw) for f in fs):
        continue
    if any(soft(g.N[f]['g'], g.N[t]['g']) for f in fs):
        lines.append(g.lab(t) + ' ⟵ ' + ' | '.join(g.lab(f) for f in fs))
used = {x for e in listed('1d821f0') for x in e['ids']}
usedsets = {frozenset(e['ids']) for e in listed('1d821f0')}
lines = [l for l in lines if sum(x in used for x in ids_of(l)) < 2]
(out / 'nests2.txt').write_text('\n'.join(lines) + '\n')

# --- compounds
EL = g.R.index('element')
parts = collections.defaultdict(list)
for e in g.E:
    if e[2] == EL:
        parts[e[1]].append(e[0])
old = set(re.findall(r'^\[(\d+)\]', (FIRST / '03-compounds' / 'batches' / 'compounds.txt').read_text(), re.M))
lines = []
for c, ps in parts.items():
    if g.IDS[c] in old or g.IDS[c] in used or not g.N[c].get('g') or len(ps) < 2:
        continue
    cw = words(g.N[c]['g'])
    pw = set().union(*(words(g.N[p].get('g')) for p in ps))
    inter = cw & pw
    if cw and inter and len(cw - inter) >= 1 and len(inter) / len(cw | pw) <= 1 / 3:
        lines.append(f"[{g.IDS[c]}] {g.mk(c)} {g.fm(c)} «{g.N[c]['g'][:110]}» = "
                     + ' + '.join(f"{g.mk(p)} {g.fm(p)} «{(g.N[p].get('g') or '?')[:60]}» [{g.IDS[p]}]" for p in ps))
(out / 'compounds2.txt').write_text('\n'.join(lines) + '\n')
h = len(lines) // 2
(out / 'compounds2a.txt').write_text('\n'.join(lines[:h]) + '\n')
(out / 'compounds2b.txt').write_text('\n'.join(lines[h:]) + '\n')

# --- near-homophones: same language, consonants alike, different roots, a shared word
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
def skel(f):
    f = re.sub(r'[^a-zþðŋχƀđ]', '', re.sub(r'\([^)]*\)', '', fold(f)))
    return re.sub('[aeiouy]', '', f)
plain = lambda f: re.sub(r'[^a-zþðŋ]', '', fold(f))
by = collections.defaultdict(list)
for i, n in enumerate(g.N):
    if n['k'] == 'word' and n.get('g') and n['f'] and not n['f'].startswith('-') and skel(n['f']):
        by[(n['l'], skel(n['f']))].append(i)
lines = []
for k, L in by.items():
    if len(L) > 40:
        continue
    for a, b in itertools.combinations(L, 2):
        ra, rb = roots(a), roots(b)
        if not ra or not rb or ra & rb:
            continue
        if not words(g.N[a]['g']) or not words(g.N[b]['g']) or not soft(g.N[a]['g'], g.N[b]['g']):
            continue
        if difflib.SequenceMatcher(None, plain(g.N[a]['f']), plain(g.N[b]['f'])).ratio() < 0.6:
            continue
        if all(x in used for x in (g.IDS[a], g.IDS[b])):
            continue
        rs = lambda r: '/'.join(sorted(g.N[x]['f'] for x in r))
        lines.append(f"{g.lab(a)} {rs(ra)}  ~  {g.fm(b)} «{g.N[b]['g'][:110]}» [{g.IDS[b]}] {rs(rb)}")
(out / 'homophones2.txt').write_text('\n'.join(lines) + '\n')

# --- shifts: derivatives of a root whose gloss shares a word with the root's, yet mostly differs
g = Graph('f9e8103')
used = {x for e in listed('f9e8103') for x in e['ids']}
DER = g.R.index('deriv')
down = collections.defaultdict(list)
for e in g.E:
    if e[2] == DER and not (len(e) > 3 and (e[3].get('nm') or e[3].get('st'))):
        down[e[0]].append(e[1])
lines = []
for r, n in enumerate(g.N):
    if n['k'] != 'root' or not n.get('g') or not words(n['g']):
        continue
    rw = words(n['g'])
    seen, todo = {r}, [(r, [r])]
    while todo:
        v, path = todo.pop()
        for y in down[v]:
            if y in seen:
                continue
            seen.add(y); todo.append((y, path + [y]))
            m = g.N[y]
            if m['l'] in {'p', 'mp', 'ep', 'np'} or m.get('x') in ('d', 'm', 'o', 'n') or not m.get('g') or g.IDS[y] in used:
                continue
            if soft(n['g'], m['g']) and len(words(m['g']) - rw) >= 2:
                lines.append(' → '.join(g.lab(x) for x in path + [y]))
(out / 'shift2.txt').write_text('\n'.join(lines) + '\n')
