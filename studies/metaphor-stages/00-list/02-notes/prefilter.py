"""Words of the graph whose Eldamo note explains an origin -> batches/chunk_0…4.jsonl (graph and list of a8c1e82).
python3 02-notes/prefilter.py OUTDIR"""
import xml.etree.ElementTree as ET, re, html, json, collections, lzma, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import graph, listed, LIST
r = ET.parse(lzma.open(LIST.parents[2] / 'source' / 'eldamo-data-0.8.14.xml.xz')).getroot()
G = graph()
ids = set(G['ids'])
have = {x for e in listed('a8c1e82') for x in e['ids']}
P = re.compile(r"because|so called|so named|named (?:for|after)|literally|\blit\.|originally (?:meant|mean|“)|"
               r"orig(?:inal)? (?:sense|meaning)|in the sense|sense of|connected (?:to|with)|related to the|"
               r"derived from .{0,40}(?:“|‘)|metaphor|figurative|extended (?:sense|meaning)|semantic|"
               r"perhaps (?:from|because|a reference)|refer(?:s|ring)? to (?:the|its)|which (?:originally|meant)", re.I)
L = {'q','s','mq','n','eq','g','nq','ns','t','ilk','on','en','p','mp','ep','np','os','aq','av','van','dan','nan','norths','lem','lin'}
out = []
for w in r.iter('word'):
    if w.get('l') not in L or w.get('page-id') not in ids: continue
    sp = w.get('speech') or ''
    if sp.startswith('phon') or sp in ('grammar', 'text', 'phrase'): continue
    nt = w.find('notes')
    if nt is None: continue
    t = re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', html.unescape(ET.tostring(nt, encoding='unicode')))).strip()
    if not P.search(t): continue
    out.append({'id': w.get('page-id'), 'lang': w.get('l'), 'form': w.get('v'), 'gloss': w.get('gloss') or '',
                'speech': sp, 'listed': w.get('page-id') in have, 'notes': t[:3000]})
print(len(out), sum(len(x['notes']) for x in out) // 4, 'tokens')
N = 5
size = -(-len(out) // N)
for k in range(N):
    outdir = Path(sys.argv[1] if len(sys.argv) > 1 else '.'); outdir.mkdir(parents=True, exist_ok=True)
    with open(outdir / f'chunk_{k}.jsonl', 'w', encoding='utf-8') as f:
        for x in out[k * size:(k + 1) * size]: f.write(json.dumps(x, ensure_ascii=False) + '\n')
