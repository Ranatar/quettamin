"""The finds of 10-check -> all.json: valid ids on today's graph, not an earlier find, not twice, not on a word the
list already files under (as 08-recheck/recheck_merge.py, with today's graph and list).
GRAPH=current python3 10-check/merge.py > 10-check/all.json"""
import sys, json, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, REPO

g = Graph()
here = Path(__file__).resolve().parent
prev = {frozenset(x) for x in json.loads((here.parent / '08-recheck' / 'prev_finds.json').read_text())}
for f in (here.parent).glob('08-recheck/out/*.json'):
    prev |= {frozenset(e['ids']) for e in json.loads(f.read_text())}
def heads(kind, ids):
    w = [x for x in ids if g.N[g.idx[x]]['k'] != 'root'] or ids
    return {w[-1]} if kind in ('shift', 'drift') else ({w[0]} if kind in ('named', 'check') else set(w))
cur = json.loads((REPO / 'app' / 'graph_unexpected.json').read_text(encoding='utf-8'))['entries']
have = collections.defaultdict(set)
for e in cur:
    for h in heads(e['kind'], [x for x in e['ids'] if x in g.idx]):
        have[h].add(e['kind'])
out, seen = [], {frozenset(e['ids']) for e in cur}
for f in sorted((here / 'out').glob('*.json')):
    for e in json.loads(f.read_text()):
        ids = e['ids']
        if not ids or not all(x in g.idx for x in ids) or frozenset(ids) in prev or frozenset(ids) in seen:
            continue
        if any(have.get(h) for h in heads(e['kind'], ids)):
            continue
        seen.add(frozenset(ids))
        out.append({'src': f.stem, **e})
print(json.dumps(out, ensure_ascii=False, indent=1))
