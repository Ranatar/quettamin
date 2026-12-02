"""The cuts of 00-list on Quettamin's own graph of today (app/graph.html) against the graph they were made on
(data/graph.json.xz): every generator runs twice, with the same list steps, and its lines are compared by the page
ids they carry. What only today's graph gives was never read by an agent -> new/<cut>.txt (without what the list
now holds); what only the old graph gave -> gone/<cut>.txt; report.json, the counts; and whether every page of
the list is on today's graph.
python3 10-check/check.py"""
import os, sys, re, json, subprocess, tempfile
from pathlib import Path
L = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(L / 'common'))
HERE = Path(__file__).resolve().parent
ids = lambda l: tuple(re.findall(r'\[(\d+)\]', l))

CUTS = [  # name, script, how it writes ('stdout' or files in OUTDIR / OUT), the files
    ('shift0', '01-computed/cands.py', 'OUT', ['cand_shift.txt']),
    ('converge0', '01-computed/conv.py', 'OUT', ['cand_conv.txt']),
    ('notes', '02-notes/prefilter.py', 'arg', [f'chunk_{k}.jsonl' for k in range(5)]),
    ('compounds', '03-compounds/compounds_batch.py', 'stdout', None),
    ('homophones', '04-homophones/homophones_batch.py', 'stdout', None),
    ('nests', '05-nests/nests_batch.py', 'stdout', None),
    ('partial', '06-partial/partial_batches.py', 'arg', ['nests2.txt', 'compounds2.txt', 'homophones2.txt', 'shift2.txt']),
    ('roots', '07-roots/roots_batch.py', 'stdout', None),
]


def run(script, how, files, graph):
    env = dict(os.environ, GRAPH=graph)
    with tempfile.TemporaryDirectory() as d:
        if how == 'stdout':
            out = subprocess.run([sys.executable, str(L / script)], env=env, capture_output=True, text=True, check=True).stdout
            return {'': out.splitlines()}
        args = [sys.executable, str(L / script)] + ([d] if how == 'arg' else [])
        subprocess.run(args, env=dict(env, OUT=d), capture_output=True, text=True, check=True, cwd=d)
        res = {}
        for f in files:
            rows = [l for l in Path(d, f).read_text(encoding='utf-8').splitlines() if l.strip()]
            res[f] = rows
        return res


def units(line, tag):
    """What a line puts before an agent: a page (notes), a pair or a tuple of pages, the pairs of a nest (later
    word, form) or of a computed shift (root, word)."""
    if line.startswith('{'):
        return {(json.loads(line)['id'],)}
    i = ids(line)
    if not i:   # S12 √ROOT(l) «…» → l. form «…» / C3 0.80 l. form «…» [roots] ~ l. form «…»: the forms
        body = re.sub(r'^[A-Z]\d+ (?:[\d.]+ )?', '', line)
        sides = [re.sub(r' «.*', '', x).strip() for x in re.split(r' → | ~ ', body)]
        return {tuple(sides) if ' → ' in body else tuple(sorted(sides))}
    if 'nests' in tag or 'shift0' in tag:   # pairs: (later word, form) of a nest, (root, word) of a shift
        return {(i[0], f) for f in i[1:]}
    return {tuple(sorted(i))}   # the order of a pair or of a compound's parts is no new matter


# app/graph.html is built (scripts/build.py) and not kept in git: a page older than the code that builds it is a
# graph of another version, as the first run of this check found out
REPO = L.parents[2]
page = REPO / 'app' / 'graph.html'
code = max(f.stat().st_mtime for f in list((REPO / 'shared').glob('*.py')) + [REPO / 'app' / 'graph_template.html'])
if not page.exists() or page.stat().st_mtime < code:
    sys.exit('app/graph.html is missing or older than shared/*.py: run scripts/build.py first')
cur = json.loads((L.parents[2] / 'app' / 'graph_unexpected.json').read_text(encoding='utf-8'))['entries']
held = {x for e in cur for x in e['ids']}
report = {}
(HERE / 'new').mkdir(exist_ok=True); (HERE / 'gone').mkdir(exist_ok=True)
for name, script, how, files in CUTS:
    old, new = run(script, how, files, 'snapshot'), run(script, how, files, 'current')
    for part in old:
        tag = name + ('-' + part.split('.')[0] if part else '')
        ou = set().union(*(units(l, tag) for l in old[part])) if old[part] else set()
        nu = set().union(*(units(l, tag) for l in new[part])) if new[part] else set()
        pages = lambda l: [x for u in units(l, tag) if isinstance(u, tuple) for x in u]
        fresh = [l for l in new[part] if units(l, tag) - ou and not (pages(l) and all(x in held for x in pages(l)))]
        gone = [l for l in old[part] if units(l, tag) - nu]
        (HERE / 'new' / f'{tag}.txt').write_text('\n'.join(fresh) + ('\n' if fresh else ''), encoding='utf-8')
        (HERE / 'gone' / f'{tag}.txt').write_text('\n'.join(gone) + ('\n' if gone else ''), encoding='utf-8')
        report[tag] = {'old': len(old[part]), 'now': len(new[part]), 'new': len(fresh), 'gone': len(gone)}
        print(tag, report[tag])
os.environ['GRAPH'] = 'current'
from graph import graph
G = graph()
on = set(G['ids'])
missing = sorted({x for e in cur for x in e['ids'] if x not in on})
report['list'] = {'entries': len(cur), 'pages missing on today\'s graph': missing}
print('list', report['list'])
(HERE / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding='utf-8')
