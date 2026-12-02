"""How the list grew: the list after every commit that changed it (data/lists.json.xz, from the first hand-picked
list, a8c1e82, to the list of 1077 entries, ec3239d, that 00-survey starts from) -> steps.json (per commit: what was added and
what left, by id set) and finds.tsv (every find of an agent: where from, and whether and when it entered).
python3 09-selection/history.py"""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from graph import steps as list_steps, LIST

steps, prev, entered = [], {}, {}
for step in list_steps():
    commit = step['commit']
    cur = {frozenset(e['ids']): e for e in step['entries']}
    add = [cur[k] for k in cur if k not in prev]
    gone = [prev[k] for k in prev if k not in cur]
    for k in cur:
        entered.setdefault(k, commit)
    steps.append({'commit': commit, 'date': step['date'], 'subject': step['subject'], 'entries': len(cur),
                  'added': [{'kind': e['kind'], 'ids': e['ids'], 'ru': e['ru']} for e in add],
                  'removed': [{'kind': e['kind'], 'ids': e['ids'], 'ru': e['ru']} for e in gone]})
    prev = cur
here = Path(__file__).resolve().parent
(here / 'steps.json').write_text(json.dumps(steps, ensure_ascii=False, indent=1))
rows = ['stage\tfile\tn\tkind\tin_list\tcommit\tru']
for f in sorted(LIST.glob('0[2-8]-*/out/*.json')):
    for n, e in enumerate(json.loads(f.read_text()), 1):
        k = frozenset(e['ids'])
        rows.append('\t'.join([f.parts[-3], f.name, str(n), e['kind'], 'yes' if k in prev else 'no', entered.get(k, '') if k in prev else '',
                               e['ru'].replace('\t', ' ').replace('\n', ' ')]))
(here / 'finds.tsv').write_text('\n'.join(rows) + '\n')
for s in steps:
    print(s['commit'], s['date'], s['entries'], f"+{len(s['added'])} -{len(s['removed'])}", s['subject'][:80])
