"""The second look at what the agents passed over: every earlier batch without what the list then held
(list of 056d378), and the id sets of all earlier finds (picked or not) for the agents to skip -> batches/re_*,
prev_finds.json. The second look at the first homophones (homophones_re.txt, list of 9855619) came first.
python3 08-recheck/recheck_batches.py OUTDIR"""
import sys, re, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import listed

L = Path(__file__).resolve().parents[1]
out = Path(sys.argv[1] if len(sys.argv) > 1 else '.')
out.mkdir(parents=True, exist_ok=True)
ids = lambda l: re.findall(r'\[(\d+)\]', l)
read = lambda p: [l for l in p.read_text().splitlines() if l.strip()]

# homophones of the first pass, without the pairs the list held
held = {frozenset(e['ids']) for e in listed('9855619')}
(out / 'homophones_re.txt').write_text('\n'.join(l for l in read(L / '04-homophones' / 'batches' / 'homophones.txt')
                                                 if frozenset(ids(l)) not in held) + '\n')

U = listed('056d378')
used = {x for e in U for x in e['ids']}
usedsets = {frozenset(e['ids']) for e in U}
prev = set()
for f in sorted(L.glob('0[2-7]-*/out/*.json')):
    for e in json.loads(f.read_text()):
        prev.add(frozenset(e['ids']))
for f in sorted((L / '08-recheck' / 'out').glob('out_homophones_re.json')):
    for e in json.loads(f.read_text()):
        prev.add(frozenset(e['ids']))
(out / 'prev_finds.json').write_text(json.dumps([sorted(s) for s in prev]))
for k in range(5):
    rows = [l for l in read(L / '02-notes' / 'batches' / f'chunk_{k}.jsonl') if json.loads(l)['id'] not in used]
    (out / f're_chunk_{k}.jsonl').write_text('\n'.join(rows) + '\n')
spec = {('03-compounds', 'compounds.txt'): lambda l: ids(l)[0] in used,
        ('06-partial', 'compounds2a.txt'): lambda l: ids(l)[0] in used,
        ('06-partial', 'compounds2b.txt'): lambda l: ids(l)[0] in used,
        ('05-nests', 'nests.txt'): lambda l: sum(x in used for x in ids(l)) >= 2,
        ('06-partial', 'nests2.txt'): lambda l: sum(x in used for x in ids(l)) >= 2,
        ('06-partial', 'shift2.txt'): lambda l: ids(l)[-1] in used,
        ('06-partial', 'homophones2.txt'): lambda l: frozenset(ids(l)) in usedsets,
        ('07-roots', 'homophones_roots.txt'): lambda l: frozenset(ids(l)) in usedsets}
for (st, name), drop in spec.items():
    rows = [l for l in read(L / st / 'batches' / name) if not drop(l)]
    (out / ('re_' + name)).write_text('\n'.join(rows) + '\n')
rows = read(out / 're_compounds.txt')
h = len(rows) // 2
(out / 're_compounds_a.txt').write_text('\n'.join(rows[:h]) + '\n')
(out / 're_compounds_b.txt').write_text('\n'.join(rows[h:]) + '\n')
