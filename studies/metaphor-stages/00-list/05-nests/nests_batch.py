"""Eldamo's nests (forms of several conceptions merged into one entry: combine, merged, filed) where a form's gloss
shares no word with the gloss of the later word -> batches/nests.txt.

Rebuilt after the fact (the original was typed into the shell): on the graph of 4655c57 it gives 705 nests, all
686 of the batch among them (19 more, probably those already in the list then).
python3 05-nests/nests_batch.py > /tmp/nests.txt"""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, words

g = Graph('4655c57')
grp = collections.defaultdict(list)
for e in g.E:
    if g.R[e[2]] in ('combine', 'merged', 'filed'):
        grp[e[1]].append(e[0])
lab = lambda i: f"{g.N[i]['l']}. {g.N[i]['f']} «{g.N[i].get('g') or '?'}» [{g.IDS[i]}]"
for t, fs in grp.items():
    tw = words(g.N[t].get('g'))
    if any(g.N[f].get('g') and not words(g.N[f]['g']) & tw for f in fs):
        print(lab(t) + ' ⟵ ' + ' | '.join(lab(f) for f in fs))
