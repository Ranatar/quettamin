import json, re, collections, unicodedata
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import graph
G = graph()   # the graph of quettamar the list was picked from (00-list/data/graph.json.xz)
N=G['nodes'];E=G['edges'];R=G['rels'];n=len(N)
inE=[[] for _ in range(n)];outE=[[] for _ in range(n)]
for k,e in enumerate(E): outE[e[0]].append(k); inE[e[1]].append(k)
STRICT={R.index(x) for x in ('deriv','element','combine','merged','filed','rootderiv')}
LOOSE={R.index(x) for x in ('cognates','cognate','see','instead')}
anc={}
def ancestors(i):
    if i in anc: return anc[i]
    s={i};t=[i]
    while t:
        for k in inE[t.pop()]:
            e=E[k]
            if e[2] in STRICT and not (len(e)>3 and e[3].get('nm')) and e[0] not in s: s.add(e[0]); t.append(e[0])
    anc[i]=s; return s
def fold(s):
    s=unicodedata.normalize('NFD',s or ''); s=''.join(c for c in s if not unicodedata.combining(c))
    s=re.sub(r'[¹²³⁴⁵⁶⁷⁸⁹⁰√✶*!^#†()\-]','',s).lower().replace('qu','q').replace('c','k').replace('ks','x').replace('ph','f')
    return re.sub(r'[^a-zþðŋ]','',s)
def lcs(a,b):
    prev=[0]*(len(b)+1)
    for x in a:
        cur=[0]
        for y in range(1,len(b)+1): cur.append(prev[y-1]+1 if x==b[y-1] else max(prev[y],cur[y-1]))
        prev=cur
    return 2*prev[-1]/(len(a)+len(b))
STOP=set('the of to in on for with by from as at or and be lit thing one that which make cause made not orig point good give without act very also kind used use into out up'.split())
LANGS={'q','s','mq','n','eq','g','nq','ns','t','ilk','on'}
late=[i for i in range(n) if N[i]['l'] in LANGS and N[i]['k'] in ('word','form') and N[i].get('x') not in ('d','o','n') and N[i].get('g') and any(N[y]['k']=='root' for y in ancestors(i))]
def gw(g): return set(x for x in re.findall('[a-z]+',re.sub(r'\[[^\]]*\]','',g.lower())) if len(x)>2 and x not in STOP)
byW=collections.defaultdict(list)
for i in late:
    for w in gw(N[i]['g']): byW[w].append(i)
done=set(); out=[]
for w,ids in byW.items():
    if len(ids)>80: continue
    for x in range(len(ids)):
        for y in range(x+1,len(ids)):
            a,b=ids[x],ids[y]
            if (min(a,b),max(a,b)) in done: continue
            done.add((min(a,b),max(a,b)))
            fa,fb=fold(N[a]['f']),fold(N[b]['f'])
            if min(len(fa),len(fb))<3 or fa==fb: continue
            s=lcs(fa,fb)
            if s<0.7: continue
            if ancestors(a)&ancestors(b): continue
            if any(E[k][2] in LOOSE and b in (E[k][0],E[k][1]) for k in inE[a]+outE[a]): continue
            common=gw(N[a]['g'])&gw(N[b]['g'])
            ra=sorted({N[r]['f'] for r in ancestors(a) if N[r]['k']=='root'})[:4]; rb=sorted({N[r]['f'] for r in ancestors(b) if N[r]['k']=='root'})[:4]
            out.append((len(common),s,f"{N[a]['l']}. {N[a].get('sp') or N[a]['f']} «{N[a]['g'][:60]}» {ra} ~ {N[b]['l']}. {N[b].get('sp') or N[b]['f']} «{N[b]['g'][:60]}» {rb} [{','.join(sorted(common))}] [{G['ids'][a]}] [{G['ids'][b]}]"))   # page ids added for 10-check
out.sort(key=lambda t:(-t[0],-t[1]))
with open(__import__('os').environ.get('OUT','/tmp')+'/cand_conv.txt','w') as f:
    for k,(c,s,t) in enumerate(out): f.write(f"C{k} {s:.2f} {t}\n")
print(len(out))
