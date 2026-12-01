import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import lzma
import json,re,xml.etree.ElementTree as ET,pickle
from collections import Counter,defaultdict
E={'ep','eq','g','en','et','eilk'}; M={'mp','maq','mq','lin','on','n','mt','ilk','dan','lem','tal'}
N={'np','nq','ns'}
def stage(l):
    return 'E' if l in E else 'M' if l in M else 'N' if l in N else 'L'
root=ET.parse(lzma.open(SOURCE_XML)).getroot()
W={}
cats={c.get('id'):(g.get('id'),c.get('label')) for g in root.iter('cat-group') for c in g.iter('cat')}
def walk(el):
    for w in el.findall('word'):
        pid=w.get('page-id')
        refs=[r.get('source','').split('/')[0] for r in w.findall('ref')]
        rec=dict(id=pid,l=w.get('l'),v=w.get('v'),gloss=w.get('gloss') or '',cat=w.get('cat'),
                 speech=w.get('speech') or '',st=stage(w.get('l')),refs=Counter(refs),
                 elems=len(w.findall('element')),derivs=len(w.findall('deriv')),
                 lit=bool(re.search(r'\(lit\.\)',w.get('gloss') or '')),
                 notes=(w.findtext('notes') or ''))
        if pid: W[pid]=rec
        walk(w)
walk(root)
pickle.dump((W,cats),open(HERE / 'W.pkl','wb'))
src=defaultdict(Counter)
for w in W.values():
    for s,n in w['refs'].items(): src[w['st']][s]+=1
for st in 'EMLN': print(st, sum(1 for w in W.values() if w['st']==st), src[st].most_common(25))
