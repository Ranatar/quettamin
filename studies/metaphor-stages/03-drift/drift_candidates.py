"""Drift section of the unexpected-etymology mode against the drift census: far shifts (dist >= 2) and reversals
that the mode lacks -> 03-drift/candidates.tsv; how the mode's own drift entries were annotated -> 03-drift/mode_check.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from collections import Counter
from pathlib import Path
D = DRIFT
U = json.load(open(GRAPH_UNEXPECTED))['entries']
inAny = {i for e in U for i in e['ids']}; inDrift = {i for e in U if e['kind'] == 'drift' for i in e['ids']}
items = {i['card']: i for i in json.load(open(D / 'items.json'))}
# the near pairs annotated later (03-drift/near/) had their own candidate pass (mode/near/)
rows = {r['card']: r for r in json.load(open(D / 'rows.json')) if r['card'] in items}
P = json.load(open(D / 'pairs.json'))
if __name__ == '__main__':
    out = []
    # 1. the mode's drift entries: which of their pairs are in the frame, and how were they annotated
    hit = []
    for c, r in rows.items():
        i = items[c]
        if i['early']['id'] in inDrift and i['late']['id'] in inDrift: hit.append(r)
    pairs_in = [p for p in P if p['early']['id'] in inDrift and p['late']['id'] in inDrift]
    out.append(f'Записей «drift» в режиме: {sum(e["kind"] == "drift" for e in U)}; их пар в рамке: {len(pairs_in)}, из них размечено {len(hit)}')
    c = Counter(r['cls'] if r['cls'] != 'shift' else f"сдвиг {r['dist']}" for r in hit)
    out.append('  разметка этих пар: ' + ', '.join(f'{k} {v}' for k, v in c.most_common()))
    best = {}
    RANK = {'none': 0, 'e': 0, 'shift1': 1, 'repl': 2, 'shift2': 3, 'shift3': 3}
    for e in (e for e in U if e['kind'] == 'drift'):
        ids = set(e['ids']); rs = [r for r in hit if items[r['card']]['early']['id'] in ids and items[r['card']]['late']['id'] in ids]
        if rs: best[e['ru']] = max(rs, key=lambda r: RANK[r['cls'] + (r['dist'] if r['cls'] == 'shift' else '')])
    cb = Counter((r['cls'] + (r['dist'] if r['cls'] == 'shift' else '')) for r in best.values())
    out.append(f'  по записям (лучшая пара записи), записей с размеченной парой {len(best)}: ' + ', '.join(f'{k} {v}' for k, v in cb.most_common()))
    out.append('  записи, где ни одна пара не дала сдвига (проверить):')
    for ru, r in best.items():
        if r['cls'] in ('none', 'e'): out.append(f"    {r['ev']} → {r['lv']}: {r['text'].split('] ', 1)[1]}  | запись: {ru[:90]}")
    # 2. candidates: far shifts and reversals not in the mode at all (neither form in any entry)
    C = [r for r in rows.values() if r['cls'] == 'shift' and (r['dist'] in '23' or r['rel'] == 'opp')
         and not (items[r['card']]['early']['id'] in inAny or items[r['card']]['late']['id'] in inAny)]
    C.sort(key=lambda r: (-int(r['dist']), r['step'], r['kind'], r['ev']))
    lines = ['\t'.join(['step', 'kind', 'early_lang', 'early_form', 'early_gloss', 'late_lang', 'late_form', 'late_gloss', 'rel', 'dist', 'src', 'tgt', 'par', 'motive', 'late_page_id'])]
    for r in C:
        e, l = items[r['card']]['early'], items[r['card']]['late']
        lines.append('\t'.join([r['step'], r['kind'], e['l'], e['v'], e['gloss'], l['l'], l['v'], l['gloss'], r['rel'], r['dist'], r['src'], r['tgt'], r['par'], r['motive'], l['id']]))
    (D / 'candidates.tsv').write_text('\n'.join(lines) + '\n')
    far = [r for r in rows.values() if r['cls'] == 'shift' and (r['dist'] in '23' or r['rel'] == 'opp')]
    out.append(f'\nДалёких сдвигов (dist≥2) и переворотов в разметке: {len(far)}; хотя бы одна форма уже есть в режиме: '
               f'{len(far) - len(C)}; новых кандидатов: {len(C)}')
    out.append('  по шагам: ' + ', '.join(f'{k} {v}' for k, v in Counter(r['step'] for r in C).most_common())
               + ' | по типу: ' + ', '.join(f'{k} {v}' for k, v in Counter(r['kind'] for r in C).most_common()))
    (D / 'mode_check.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
