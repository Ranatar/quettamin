import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle,re
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
exec(open(HERE / 'an4.py').read().split('for st in')[0].split('W,cats=')[0])  # nothing
MAC={'PW':'природа','AN':'природа','AV':'природа','BP':'тело','FD':'вещи','CA':'вещи','DF':'вещи','PA':'вещи','WH':'вещи',
 'MO':'простр/время','SR':'простр/время','QN':'простр/время','TM':'простр/время','SP':'чувства',
 'MK':'люди/общ','SO':'люди/общ','PT':'люди/общ','LJ':'люди/общ','EM':'эмоции','MT':'ум','LM':'речь','RB':'вера','GR':None}
G=lambda w: MAC.get(cats[w['cat']][0]) if w.get('cat') in cats else None
STOP=set('a an the of to in or and be lit one that is as by for with from on at it its make made thing something who which very out up down off over into become cause have get go'.split())
def senses(g):
    g=re.sub(r'\*?\(lit\.\).*','',g); g=re.sub(r'\[.*?\]|\(.*?\)','',g)
    return [s.strip(' *?‽!') for s in re.split(r'[;,]',g) if s.strip(' *?‽!')]
# token -> macro map from words whose sense is a single word
tm=defaultdict(Counter)
for w in W.values():
    m=G(w)
    if not m: continue
    for s in senses(w['gloss']):
        s=s.lower()
        s=re.sub(r'^(to|a|an|the|be) ','',s)
        if re.fullmatch(r'[a-z]+',s): tm[s][m]+=1
def macro_of_gloss(g):
    c=Counter()
    for s in senses(g)[:3]:
        s=re.sub(r'^(to|a|an|the|be) ','',s.lower())
        for t in re.findall(r'[a-z]+',s):
            if t in STOP: continue
            if t in tm and sum(tm[t].values())>=2:
                m,n=tm[t].most_common(1)[0]
                if n/sum(tm[t].values())>=0.6: c[m]+=1
            break
    return set(c) if c else set()
byLV=defaultdict(list)
for w in W.values(): byLV[(w['l'],w['v'])].append(w)
isroot=lambda w: w['speech'].startswith('root')
def find_root(w,depth=0):
    if depth>5: return None
    for (l,v) in w['D']:
        if l=='?':
            P={'E':['ep','eq','g'],'M':['mp','on','mq','n'],'L':['p','aq','os','q','s'],'N':['np','p']}[w['st']]
            cands=[c for p in P for c in byLV.get((p,v),[])]
        else:
            cands=byLV.get((l,v)) or []
        for c in cands:
            if isroot(c): return c
            r=find_root(c,depth+1)
            if r: return r
    return None
rows=[]
cov=Counter()
for w in W.values():
    if w['st']=='N' or isroot(w) or w['l'] in('p','mp','ep','np'): continue
    tg=G(w)
    if not tg: continue
    r=find_root(w)
    if not r: continue
    rg=macro_of_gloss(r['gloss']); cov['all']+=1
    if not rg: continue
    cov['ok']+=1
    rows.append(dict(id=w['id'],st=w['st'],tg=tg,rg=rg,root=r['v'],cross=tg not in rg,src=None))
print(cov)
import importlib.util
spec=open(HERE / 'an3.py').read().split('pickle.dump(None')[0]
ns={'__file__': __file__}; exec(spec,ns)
for r in rows: r['src']=ns['src_class'](W[r['id']])
pickle.dump(rows,open(HERE / 'der.pkl','wb'))
ABS={'эмоции','ум','речь','вера','люди/общ'}
CON={'природа','тело','вещи','чувства'}
for st in 'EML':
    R=[r for r in rows if r['st']==st]
    def f(R):
        n=len(R); x=sum(r['cross'] for r in R)
        ca=sum(1 for r in R if r['cross'] and r['tg'] in ABS and r['rg']<=CON|{'простр/время'})
        ac=sum(1 for r in R if r['cross'] and r['tg'] in CON and r['rg']<=ABS)
        return f'n={n} межобл={100*x/n:.1f}%  конкр→абстр={100*ca/n:.1f}%  абстр→конкр={100*ac/n:.1f}%'
    print(st,f(R))
    for s in sorted({x for r in R for x in r['src']}):
        RR=[r for r in R if s in r['src']]
        if len(RR)>=60: print('    ',s,f(RR))
