"""Bold shifts (leap >= 2) of the census that the unexpected-etymology mode lacks -> 02-census/candidates.tsv"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from pathlib import Path
C = CENSUS
U = json.load(open(GRAPH_UNEXPECTED))['entries']
inU = {i for e in U for i in e['ids']}
frame = {i['id']: i for i in json.load(open(FRAME))}
R = [r for r in json.load(open(C / 'final.json')) if r['leap'] in ('2', '3') and r['id'] not in inU]
R.sort(key=lambda r: (-int(r['leap']), r['st'], r['l'], r['v']))
rows = ['\t'.join(['page_id', 'lang', 'form', 'gloss', 'base', 'leap', 'mech', 'src', 'tgt', 'par', 'motive', 'stage', 'source', 'how'])]
for r in R:
    rows.append('\t'.join([r['id'], r['l'], r['v'], r['gloss'], ' + '.join(frame[r['id']]['base']), r['leap'], r['mech'], r['src'], r['tgt'], r['par'], r['motive'], r['st'], r['cell'], r['how']]))
open(C / 'candidates.tsv', 'w').write('\n'.join(rows) + '\n')
print(len(R))
