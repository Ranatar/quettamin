import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import json,pickle,re
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W.pkl','rb'))
U=json.load(open(HERE / 'list-1077' / 'graph_unexpected.json'))['entries']
isroot=lambda w: w['speech'].startswith('root') or w['l'] in('p','mp','ep','np')
SG={'E':['QL','GL','PME','PE13','PE14','PE15','PE16','LT1A','LT2A','LT1','LT2','MC'],
    'M':['Ety','EtyAC','PE22','PE23','PE19','PE21','LR','LRI','PE18','TI','SD','WR'],
    'L':['PE17','WJ','LotR','SA','UT','UTI','PE22','PM','PMI','PE19','VT47','VT42','PE18','PE23','S','VT49','NM','MR','Let','VT48','RGEO','SI']}
def report(kind, target_fn, pool_fn):
    sel=Counter(); pool=Counter(); ssrc=defaultdict(Counter); psrc=defaultdict(Counter)
    tgt=set()
    for e in U:
        if e['kind'] not in kind: continue
        for w in target_fn(e): tgt.add(w['id'])
    for w in W.values():
        if not pool_fn(w): continue
        st=w['st']; pool[st]+=1; inS=w['id'] in tgt
        if inS: sel[st]+=1
        for s in set(w['refs']):
            psrc[st][s]+=1
            if inS: ssrc[st][s]+=1
    nopool=sum(1 for i in tgt if not pool_fn(W[i]))
    print('==',kind,'targets',len(tgt),'outside pool',nopool)
    for st in 'EMLN':
        if pool[st]: print(f' {st}: {sel[st]}/{pool[st]} = {1000*sel[st]/pool[st]:.1f}‰')
        for s in SG.get(st,[]):
            if psrc[st][s]>=40: print(f'    {s:6} {ssrc[st][s]:4}/{psrc[st][s]:5} = {1000*ssrc[st][s]/psrc[st][s]:6.1f}‰')
first=lambda e:[W[e['ids'][0]]] if e['ids'][0] in W else []
nonroot=lambda e:[W[i] for i in e['ids'] if i in W and not isroot(W[i])]
report({'named'}, first, lambda w: w['elems']>0 and not isroot(w))
report({'shift'}, nonroot, lambda w: not isroot(w) and w['derivs']>0)
report({'homophone','converge'}, nonroot, lambda w: not isroot(w))
report({'named','shift','homophone','converge','check'}, nonroot, lambda w: not isroot(w))
