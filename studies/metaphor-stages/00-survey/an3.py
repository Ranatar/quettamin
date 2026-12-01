import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle,re,json
from collections import Counter,defaultdict
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
byLV=defaultdict(list)
for w in W.values(): byLV[(w['l'],w['v'])].append(w)
G=lambda w: cats[w['cat']][0] if w.get('cat') in cats else None
STOP=set('a an the of to in or and be (lit.) lit. one that is as by for with from on at it its make made thing something who which'.split())
def toks(g): return {t for t in re.findall(r"[a-z]+",g.lower().replace('(lit.)','')) if t not in STOP and len(t)>2}
def lit_part(g):
    m=re.search(r'\*?\(lit\.\)\s*(.*)$',g); return m.group(1) if m else None
def main_gloss(g): return re.split(r',?\s*\*?\(lit\.\)',g)[0]
def src_class(w):
    r=set(w['refs']); st=w['st']; out=set()
    if st=='E':
        for s in ('QL','GL','PME'):
            if s in r: out.add(s)
        if r & {'LT1','LT2','LT1A','LT2A','LT1I','LT2I'}: out.add('LT')
        if r & {'PE13','PE14','PE15','PE16','GG','PE12'}: out.add('PE13-16')
    elif st=='M':
        if r & {'Ety','EtyAC'}: out.add('Ety')
        if r & {'PE22','PE23','PE19','PE21','PE18'}: out.add('PE18-23')
        if r & {'LR','LRI','TI','SD','WR','SM','RS','TII','WRI'}: out.add('HoMe-нарратив')
    elif st=='L':
        if 'PE17' in r: out.add('PE17(WPP)')
        if r & {'LotR','SA','UT','S','RGEO','Let'}: out.add('LotR/S/UT')
        if r & {'WJ','MR','PM','NM','VT47','VT48','VT49','VT39'}: out.add('поздние эссе')
    return out or {'прочее'}
pickle.dump(None,open('/dev/null','wb'))
# ---- compounds
rows=[]
for w in W.values():
    if w['st']=='N' or not w['E'] or w['speech'].startswith('root') or w['l'] in ('p','mp','ep'): continue
    if w['speech'] in('suf','pref','grammar','phoneme'): continue
    els=[]
    for (l,v) in w['E']:
        l2=w['l'] if l=='?' else l
        c=byLV.get((l2,v))
        if c: els.append(c[0])
    if len(els)<2: continue
    eg=set(); 
    for e in els: eg|=toks(e['gloss'])
    mg=toks(main_gloss(w['gloss']))
    if not mg: continue
    nc = not (mg & eg)
    tg=G(w); egs={G(e) for e in els}-{None}
    rows.append(dict(id=w['id'],st=w['st'],src=src_class(w),nc=nc,tg=tg,egs=egs,lit=lit_part(w['gloss']) is not None,
                     proper=w['speech'] in('pn','place-name','masc-name','fem-name','n?') or w['v'][:1].isupper()))
pickle.dump(rows,open(HERE / 'comp.pkl','wb'))
def pr(title,f):
    print('##',title)
    for st in 'EML':
        R=[r for r in rows if r['st']==st]
        print(' ',st,f(R))
        for s in sorted({x for r in R for x in r['src']}):
            RR=[r for r in R if s in r['src']]
            if len(RR)>=40: print('     ',s,f(RR))
def rate(R,p): n=len(R); k=sum(1 for r in R if p(r)); return f'{k}/{n}={100*k/max(n,1):.1f}%'
pr('несводимые к частям (глосса не пересекается с частями), нарицательные',lambda R: rate([r for r in R if not r['proper']],lambda r:r['nc']))
pr('то же, имена собственные',lambda R: rate([r for r in R if r['proper']],lambda r:r['nc']))
pr('межобластные: смысловая группа сложения не совпадает ни с одной из групп частей (у кого все cat есть)',
   lambda R: rate([r for r in R if r['tg'] and r['egs'] and not r['proper']],lambda r:r['tg'] not in r['egs']))
pr('с явным (lit.) в глоссе',lambda R: rate(R,lambda r:r['lit']))
