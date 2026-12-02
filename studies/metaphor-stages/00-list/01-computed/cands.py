import json, re, collections, unicodedata
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import graph
G = graph()   # the graph of quettamar the list was picked from (00-list/data/graph.json.xz)
N=G['nodes'];E=G['edges'];R=G['rels'];IDS=G['ids'];DER=R.index('deriv')
out=collections.defaultdict(list)
for e in E:
    if e[2]==DER and not (len(e)>3 and (e[3].get('nm') or e[3].get('st'))): out[e[0]].append(e[1])
STOP=set('the of to in on for with by from as at or and be lit orig thing one that which make cause made not a an is it its esp especially etc something someone person become being have has into out up down off over very also used use other kind small great'.split())
def words(g): return {w[:5] for w in re.findall('[a-z]+',re.sub(r'\[[^\]]*\]','',(g or '').lower())) if len(w)>2 and w not in STOP}
PRIM={'p','mp','ep','np'}
lab=lambda i:(N[i]['l'],N[i].get('sp') or N[i]['f'])
rows=collections.OrderedDict()
for r,n in enumerate(N):
    if n['k']!='root': continue
    seen={r};todo=[r];items=[]
    while todo:
        v=todo.pop()
        for y in out[v]:
            if y in seen: continue
            seen.add(y);todo.append(y)
            m=N[y]
            if m['l'] not in PRIM and m.get('x') not in ('d','m','o','n') and m.get('g'): items.append(y)
    rw=words(n.get('g'))
    if not rw or not items: continue
    bridged=set()
    for z in items:
        zw=words(N[z]['g'])
        if zw&rw: bridged|=zw
    for y in items:
        yw=words(N[y]['g'])
        if yw and not (yw&(rw|bridged)):
            key=(r, N[y]['g'][:40].lower())
            rows.setdefault(key,[]).append(y)
with open(__import__('os').environ.get('OUT','/tmp')+'/cand_shift.txt','w') as f:
    for k,(key,ys) in enumerate(rows.items()):
        r=key[0]
        forms=', '.join(f"{N[y]['l']}. {N[y].get('sp') or N[y]['f']}" for y in ys)
        f.write(f"S{k} √{N[r]['f']}({N[r]['l']}) «{(N[r].get('g') or '')[:60]}» → {forms} «{N[ys[0]]['g'][:90]}» "
                + ' '.join(f"[{G['ids'][x]}]" for x in [r] + ys) + "\n")   # the page ids (root, words), added for 10-check
print(len(rows))
# explained: (lit.)/(orig.) glosses of non-primitive words, minus causative/inchoative patterns
CAUS=re.compile(r'\((?:lit|orig)\.\)\s*(?:to\s+)?(?:make|cause|be|become|start|let|have)\b', re.I)
ex=[]
for i,n in enumerate(N):
    g=n.get('g') or ''
    if n['l'] in PRIM or n.get('x') in ('d','m','o') or n['k']=='root': continue
    if (re.search(r'\((?:lit|orig)\.\)|literally', g) and not CAUS.search(g)) or n.get('ex'):
        ex.append(i)
with open(__import__('os').environ.get('OUT','/tmp')+'/cand_expl.txt','w') as f:
    for k,i in enumerate(ex):
        f.write(f"X{k} {N[i]['l']}. {N[i].get('sp') or N[i]['f']} «{(N[i].get('g') or '')[:120]}»{' [ex]' if N[i].get('ex') else ''}{' [name]' if N[i].get('x')=='n' else ''}\n")
print(len(ex))
