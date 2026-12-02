"""Compounds whose gloss shares no word with the glosses of their parts (first pass) -> batches/compounds.txt.

Rebuilt after the fact: the original was typed into the shell and not kept. On the graph of b0f0845 it gives
2692 compounds, 2447 of the 2541 in the batch kept (96%); the original also took some words with one part and
left out some with a suffix part. The batch the agent read is batches/compounds.txt as it was.
python3 03-compounds/compounds_batch.py > /tmp/compounds.txt"""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import Graph, words

g = Graph('b0f0845')
EL = g.R.index('element')
parts = collections.defaultdict(list)
for e in g.E:
    if e[2] == EL and e[0] not in parts[e[1]]:
        parts[e[1]].append(e[0])
for c, ps in parts.items():
    if len(ps) < 2 or not g.N[c].get('g'):
        continue
    cw = words(g.N[c]['g'])
    pw = set().union(*(words(g.N[p].get('g')) for p in ps))
    if cw and not cw & pw:
        print(f"[{g.IDS[c]}] {g.mk(c)} {g.fm(c)} «{g.N[c]['g'][:110]}» = "
              + ' + '.join(f"{g.mk(p)} {g.fm(p)} «{(g.N[p].get('g') or '?')[:60]}» [{g.IDS[p]}]" for p in ps))
