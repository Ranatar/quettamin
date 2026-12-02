"""The finds of the second look -> re_all.json: valid ids, not an earlier find, not twice, and not on a word the
list already files under (its head: the derivative of a shift or drift, the word of a name or check, both words
of a pair); graph and list of c9d818a's parent 056d378. re_dropped.json is what was then left out by hand.
python3 08-recheck/recheck_merge.py > /tmp/re_all.json"""
import sys, json, glob, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, listed

g = Graph('056d378')
here = Path(__file__).resolve().parent
prev = {frozenset(x) for x in json.loads((here / 'prev_finds.json').read_text())}
def heads(kind, ids):
    w = [x for x in ids if g.N[g.idx[x]]['k'] != 'root'] or ids
    return {w[-1]} if kind in ('shift', 'drift') else ({w[0]} if kind in ('named', 'check') else set(w))
have = collections.defaultdict(set)
for e in listed('056d378'):
    for h in heads(e['kind'], e['ids']):
        have[h].add(e['kind'])
out, seen = [], set()
for f in sorted((here / 'out').glob('out_re_*.json')):
    for e in json.loads(f.read_text()):
        ids = e['ids']
        if not ids or not all(x in g.idx for x in ids) or frozenset(ids) in prev or frozenset(ids) in seen:
            continue
        if any(have.get(h) for h in heads(e['kind'], ids)):
            continue
        seen.add(frozenset(ids))
        out.append({'src': f.stem[7:], **e})
print(json.dumps(out, ensure_ascii=False))
