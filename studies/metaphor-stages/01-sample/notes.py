"""Second pass: for every word with a shift (leap >= 1), what its Eldamo note says of the shift.
T: the note gives Tolkien's own explanation or translation; S: an interpretation of Paul Strack or another
scholar; D: the note documents the word without motivating the shift; -: no note. The heuristic was checked by
hand over all 163 notes; three verdicts are corrected below (C483: Strack's 'perhaps originally meaning'; C434, C529: the note does not touch the shift)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, pickle, re
from pathlib import Path
DATA = SAMPLE_DATA
W, cats = pickle.load(open(WORDS, 'rb'))
S = {s['card']: s for s in json.load(open(DATA / 'sample.json'))}
A = {l.split('\t')[0]: l.split('\t') for l in open(DATA / 'ann_v2.tsv')}
MANUAL = {'C483': 'S', 'C434': 'D', 'C529': 'D'}
res = {}
for k, a in A.items():
    if a[1] in ('0', 'x', 'e'): continue
    n = re.sub(r'<[^>]+>', '', W[S[k]['id']]['notes'])
    if not n.strip(): c = '-'
    elif re.search(r'Tolkien (said|explained|wrote|stated|noted|described|indicated)|translat|meaning “|literally', n, re.I) and not re.search(r'I think|I suspect|I would guess', n): c = 'T'
    elif re.search(r'I think|probably|perhaps|seems|might be|may be|suggested|more literally|apparently|presumably|I suspect', n, re.I): c = 'S'
    else: c = 'D'
    res[k] = MANUAL.get(k, c)
open(DATA / 'notes_cls.tsv', 'w').write('\n'.join(f'{k}\t{v}' for k, v in res.items()))
print(len(res))
