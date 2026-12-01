import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import lzma
import re,xml.etree.ElementTree as ET,pickle
from collections import Counter
W,cats=pickle.load(open(HERE / 'W.pkl','rb'))
root=ET.parse(lzma.open(SOURCE_XML)).getroot()
def walk(el):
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
        walk(w)
walk(root)
pickle.dump((W,cats),open(HERE / 'W2.pkl','wb'))
for st in 'EMLN':
    ws=[w for w in W.values() if w['st']==st]
    print(st,len(ws),'compounds',sum(1 for w in ws if w['E']),'derived',sum(1 for w in ws if w['D']),
          'notes>0',sum(1 for w in ws if w['notes']),'mean notes chars',int(sum(len(w['notes']) for w in ws)/len(ws)))
