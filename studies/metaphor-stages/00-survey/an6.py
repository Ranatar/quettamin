import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle,random,json
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
der=pickle.load(open(HERE / 'der.pkl','rb'))
ABS={'эмоции','ум','речь','вера','люди/общ'}; CON={'природа','тело','вещи','чувства'}
def boot(R,f,n=2000):
    v=[f(random.choices(R,k=len(R))) for _ in range(n)]; v.sort(); return v[int(.025*n)],v[int(.975*n)]
random.seed(1)
cr=lambda R: 100*sum(r['cross'] for r in R)/len(R)
for st in 'EML':
    R=[r for r in der if r['st']==st]; print(st,'межобл',round(cr(R),1),'95%',[round(x,1) for x in boot(R,cr)])
for s in ['PME','QL','GL','Ety','PE17(WPP)','поздние эссе','LotR/S/UT']:
    R=[r for r in der if s in r['src']]; print(s,round(cr(R),1),[round(x,1) for x in boot(R,cr)])
# flow matrices
M=['природа','тело','вещи','чувства','простр/время','люди/общ','эмоции','ум','речь','вера']
for st in 'EML':
    R=[r for r in der if r['st']==st and r['cross'] and len(r['rg'])==1]
    c=Counter((next(iter(r['rg'])),r['tg']) for r in R)
    print('==',st,len(R),'топ переходов:',', '.join(f'{a}→{b} {100*n/len(R):.0f}%' for (a,b),n in c.most_common(10)))
    tgtc=Counter(r['tg'] for r in R); srcc=Counter(next(iter(r['rg'])) for r in R)
    print('   цели межобл.:',', '.join(f'{m} {100*tgtc[m]/len(R):.0f}' for m in M))
    print('   источники   :',', '.join(f'{m} {100*srcc[m]/len(R):.0f}' for m in M))
print()
for s,cond in [('PME',lambda r:'PME' in r['src']),]:
    for r in [r for r in der if cond(r) and r['cross']][:40]:
        w=W[r['id']]; print(f"  {w['l']} {w['v']} «{w['gloss'][:50]}» < {r['root']} {sorted(r['rg'])}→{r['tg']}")
