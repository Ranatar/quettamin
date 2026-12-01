import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle,random,re
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
src=open(HERE / 'an5.py').read()
ns={'__file__': __file__}; exec(src.split('rows=[]')[0],ns)   # defs: MAC,G,find_root
G=ns['G']; find_root=ns['find_root']; isroot=ns['isroot']
fam=defaultdict(list)
for w in W.values():
    if w['st']=='N' or isroot(w) or w['l'] in('p','mp','ep','np'): continue
    g=G(w)
    if not g: continue
    r=find_root(w)
    if r: fam[r['id']].append((w,g))
ABS={'эмоции','ум','речь','вера','люди/общ'}
rows=[]
for rid,ms in fam.items():
    for w,g in ms:
        others=Counter(gg for ww,gg in ms if ww['id']!=w['id'])
        if sum(others.values())<3: continue
        core,n=others.most_common(1)[0]
        if n/sum(others.values())<0.5: continue
        rows.append(dict(st=w['st'],tg=g,core=core,cross=g!=core and others[g]==0,src=ns_src(w) if False else None))
random.seed(3)
def ci(R,f):
    v=sorted(f(random.choices(R,k=len(R))) for _ in range(2000)); return f'{f(R):.0f}% [{v[50]:.0f}–{v[1950]:.0f}]'
for st in 'EML':
    R=[r for r in rows if r['st']==st]; X=[r for r in R if r['cross']]
    print(st,'n',len(R),'одиночки вне ядра семьи',ci(R,lambda R:100*sum(r['cross'] for r in R)/len(R)),
      '| из них цель абстр.',ci(X,lambda R:100*sum(r['tg'] in ABS for r in R)/len(R)),
      'ядро конкр→цель абстр.',ci(X,lambda R:100*sum(r['tg'] in ABS and r['core'] not in ABS for r in R)/len(R)))
