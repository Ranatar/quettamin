"""Final census table: the adjudicated reading where there is one, otherwise the census reading (for a word read
twice without a shift disagreement, the first), and the reference reading for the 540 sample words.
-> 02-census/final.json (one record per frame word)"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from collections import Counter
from pathlib import Path
C = CENSUS; DATA = SAMPLE_DATA
from schemes import LEAP, MECH, GROUPS
frame = json.load(open(FRAME))
reads = json.load(open(C / 'merged.json')); amap = json.load(open(C / 'adj_map.json'))
adjr = {}
for f in sorted((C / 'adj_out').glob('a*.tsv')):
    for l in open(f):
        if not l.strip(): continue
        r = l.rstrip('\n').split('\t'); r += [''] * (8 - len(r))
        assert r[0] in amap and r[1] in LEAP and r[2] in MECH and r[3] in GROUPS and r[4] in GROUPS, r
        adjr[amap[r[0]]] = dict(leap=r[1], mech=r[2], src=r[3], tgt=r[4], par=r[5], conf=r[6], motive=r[7])
missing = set(amap.values()) - set(adjr)
assert not missing, f'{len(missing)} adjudications missing'
sample = {s['id']: s['card'] for s in json.load(open(DATA / 'sample.json'))}
ref = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(DATA / 'ann_v2.tsv')}
out = []; how = Counter()
for it in frame:
    rec = {k: it[k] for k in ('id', 'l', 'v', 'st', 'cell', 'kind', 'proper', 'gloss', 'notes', 'lit')}
    if it['id'] in sample:
        a = ref[sample[it['id']]]
        rec.update(leap=a[1] if a[1] != 'x' else 'e', mech=a[2], src=a[3], tgt=a[4], par=a[5], conf='', motive='', how='эталон')
    elif it['id'] in adjr:
        rec.update(adjr[it['id']]); rec['how'] = 'сверка'
    else:
        r = reads[it['id']][0]
        rec.update({k: r[k] for k in ('leap', 'mech', 'src', 'tgt', 'par', 'conf', 'motive')}); rec['how'] = 'двойная' if len(reads[it['id']]) == 2 else 'одна'
    how[rec['how']] += 1; out.append(rec)
json.dump(out, open(C / 'final.json', 'w'), ensure_ascii=False)
print(len(out), dict(how), Counter(r['leap'] for r in out))
# what the adjudication did
ch = Counter()
for wid, a in adjr.items():
    rs = reads[wid]; ch[(' / '.join(r['leap'] for r in rs), a['leap'])] += 1
print(sorted(ch.items(), key=lambda x: -x[1])[:15])
