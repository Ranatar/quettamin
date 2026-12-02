import xml.etree.ElementTree as ET, re, html, json, collections
r = ET.parse('/home/claude/eldamo/src/data/eldamo-data.xml').getroot()
G = json.loads(re.search(r'id="graph-data">(.*?)</script>', open('/home/claude/quettamar/index.html', encoding='utf-8').read(), re.S).group(1).replace('<\\/', '</'))
ids = set(G['ids'])
have = {x for e in json.load(open('/home/claude/quettamar/data/unexpected.json'))['entries'] for x in e['ids']}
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
    with open(f'/home/claude/ux_notes/chunk_{k}.jsonl', 'w', encoding='utf-8') as f:
        for x in out[k * size:(k + 1) * size]: f.write(json.dumps(x, ensure_ascii=False) + '\n')
