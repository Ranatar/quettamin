import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle,random,json
from collections import Counter
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
der=pickle.load(open(HERE / 'der.pkl','rb')); comp=pickle.load(open(HERE / 'comp.pkl','rb'))
ABS={'эмоции','ум','речь','вера','люди/общ'}
random.seed(2)
def ci(R,f,n=2000):
    v=sorted(f(random.choices(R,k=len(R))) for _ in range(n)); return f'{f(R):.0f}% [{v[50]:.0f}–{v[1950]:.0f}]'
sh=lambda p: (lambda R: 100*sum(1 for r in R if p(r))/len(R))
for st in 'EML':
    R=[r for r in der if r['st']==st and r['cross'] and len(r['rg'])==1]
    print(st,'цель абстрактна',ci(R,sh(lambda r:r['tg'] in ABS)),' источник простр/время',ci(R,sh(lambda r:'простр/время' in r['rg'])),
          ' цель тело/вещи',ci(R,sh(lambda r:r['tg'] in('тело','вещи'))),' цель эмоции',ci(R,sh(lambda r:r['tg']=='эмоции')),' источник эмоции',ci(R,sh(lambda r:'эмоции' in r['rg'])))
# selection: hand-picked shift targets among derivation pool, by stage & source
U=json.load(open(HERE / 'list-1077' / 'graph_unexpected.json'))['entries']
sel={k:set() for k in ('shift','named','any')}
for e in U:
    for i in e['ids']:
        sel['any'].add(i)
        if e['kind'] in sel: sel[e['kind']].add(i)
for name,pool,key in [('сдвиги среди производных',der,'shift'),('сложения-образы среди сложений',[r for r in comp if not r['proper']],'named')]:
    print('==',name)
    for st in 'EML':
        R=[r for r in pool if r['st']==st]
        k=sum(1 for r in R if r['id'] in sel[key]); ka=sum(1 for r in R if r['id'] in sel['any'])
        print(f'  {st}: в разделе {k}/{len(R)}={100*k/len(R):.1f}%, в любом разделе {ka}={100*ka/len(R):.1f}%')
        for s in ['QL','GL','PME','LT','Ety','PE18-23','PE17(WPP)','LotR/S/UT','поздние эссе']:
            RR=[r for r in R if s in r['src']]
            if len(RR)>=50:
                k=sum(1 for r in RR if r['id'] in sel[key]); ka=sum(1 for r in RR if r['id'] in sel['any'])
                print(f'      {s:14} {k}/{len(RR)}={100*k/len(RR):.1f}%  любой {100*ka/len(RR):.1f}%')
