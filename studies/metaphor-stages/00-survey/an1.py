import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import json,pickle,re
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W.pkl','rb'))
U=json.load(open(HERE / 'list-1077' / 'graph_unexpected.json'))['entries']
isroot=lambda w: w['speech'].startswith('root') or w['l'] in('p','mp','ep','np') 
print(Counter(w['speech'] for w in W.values() if w['l'] in ('p','mp','ep')).most_common(8))
print('roots with cat', sum(1 for w in W.values() if isroot(w) and w['cat']), sum(1 for w in W.values() if isroot(w)))
print('words with cat by stage', {s:(sum(1 for w in W.values() if w['st']==s and w['cat']), sum(1 for w in W.values() if w['st']==s)) for s in 'EMLN'})
# stage signature of entries
sig=defaultdict(Counter)
for e in U:
    ws=[W[i] for i in e['ids'] if i in W]
    nonroot=[w for w in ws if not isroot(w)]
    s=''.join(sorted(set(w['st'] for w in (nonroot or ws))))
    sig[e['kind']][s]+=1
for k,v in sig.items(): print(k, v.most_common())
