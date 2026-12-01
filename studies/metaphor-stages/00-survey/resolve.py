import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import json,lzma,sys,xml.etree.ElementTree as ET
from collections import defaultdict
src=sys.argv[1]; un=sys.argv[2]
ids={}
for ev,el in ET.iterparse(lzma.open(src)):
    if el.tag=='word':
        pid=el.get('page-id')
        if pid: ids[pid]=(el.get('l'),el.get('v'),el.get('gloss') or '')
        for c in list(el):
            if c.tag!='word': el.remove(c)
d=json.load(open(un))
by=defaultdict(list)
for e in d['entries']:
    ws='; '.join('%s %s «%s»'%ids.get(i,('?',i,'')) for i in e['ids'])
    by[e['kind']].append(ws+' :: '+e['ru'])
for k,v in by.items():
    open(HERE / 'list-1077' / ('%s.txt' % k), 'w').write('\n'.join(v))
    print(k,len(v))
