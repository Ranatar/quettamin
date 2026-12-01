"""Words of Eldamo with their stage, sources, notes, elements and derivations -> common/words.pkl (input of frame.py)."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import re, lzma, pickle, xml.etree.ElementTree as ET
from pathlib import Path
SRC = SOURCE_XML
from collections import Counter, defaultdict
E={'ep','eq','g','en','et','eilk'}; M={'mp','maq','mq','lin','on','n','mt','ilk','dan','lem','tal'}
N={'np','nq','ns'}
def stage(l):
    return 'E' if l in E else 'M' if l in M else 'N' if l in N else 'L'
root=ET.parse(lzma.open(SRC)).getroot()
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

def walk2(el):
    for w in el.findall('word'):
        pid=w.get('page-id'); l=w.get('l')
        els=set(); ders=set()
        for x in w.findall('element'): els.add((x.get('l') or l, x.get('v')))
        for x in w.findall('deriv'): ders.add((x.get('l') or l, x.get('v')))
        for r in w.findall('ref'):
            for x in r.findall('element'): els.add(('?',x.get('v')))
            for x in r.findall('deriv'): ders.add(('?',x.get('v')))
        if pid:
            W[pid]['E']=els; W[pid]['D']=ders
            W[pid]['before']=[(b.get('l'),b.get('v')) for b in w.findall('before')]
        walk2(w)
walk2(root)
pickle.dump((W, cats), open(WORDS, 'wb'))
print(len(W), 'words')
