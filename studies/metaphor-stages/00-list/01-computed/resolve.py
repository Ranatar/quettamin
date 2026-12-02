import json, re, sys, collections
sys.path.insert(0, '.')
from unexpected_spec import E
html = open(sys.argv[1], encoding='utf-8').read()
G = json.loads(re.search(r'id="graph-data">(.*?)</script>', html, re.S).group(1).replace('<\\/', '</'))
N = G['nodes']; IDS = G['ids']; R = G['rels']
by = collections.defaultdict(list)
for i, n in enumerate(N):
    by[(n['l'], n['f'])].append(i)
    if n.get('sp'): by[(n['l'], n['sp'])].append(i)
inE = collections.defaultdict(list)
STRICT = {R.index(x) for x in ('deriv', 'element', 'combine', 'merged', 'filed', 'rootderiv')}
for e in G['edges']:
    if e[2] in STRICT: inE[e[1]].append(e[0])
def anc(i):
    s = {i}; t = [i]
    while t:
        for y in inE[t.pop()]:
            if y not in s: s.add(y); t.append(y)
    return s
out = []; bad = 0
for kind, refs, ru, en in E:
    ids = []
    for ref in refs:
        l, f = ref.split('|', 1)
        hit = by.get((l, f), [])
        if len(hit) != 1:
            print('REF', kind, ref, len(hit), [(N[i]['l'], N[i]['f'], N[i]['k']) for i in hit][:3]); bad += 1
            continue
        ids.append(hit[0])
    if kind == 'shift' and ids:
        roots = [i for i in ids if N[i]['k'] == 'root']
        for i in ids:
            if N[i]['k'] != 'root' and not any(r in anc(i) for r in roots):
                print('NOT FROM ROOT', refs, N[i]['l'], N[i]['f']); bad += 1
    out.append({'kind': kind, 'ids': [IDS[i] for i in ids], 'ru': ru, 'en': en})
print('entries', len(out), 'problems', bad, collections.Counter(x['kind'] for x in out))
if len(sys.argv) > 2 and not bad:
    json.dump({'about': {'ru': 'Неожиданные этимологии, отобранные вручную по графу (Eldamo %s)' % G['version'],
                         'en': 'Unexpected etymologies, picked by hand from the graph (Eldamo %s)' % G['version']},
               'entries': out}, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
