"""Merge neo outputs: per item (type:id) one or two annotations; doubles -> κ; disagreements on shift yes/no or on
bold (leap >= 2) -> 05-neo/adjudicate.json; bridge agreement with the census. -> 05-neo/merged.json, 05-neo/agreement.txt"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from collections import Counter
from pathlib import Path
from stats import kappa
N = NEO
slots = json.load(open(N / 'slots.json'))
final = {i['id']: i for i in json.load(open(CENSUS / 'final.json'))}
sh = lambda x: 'e' if x == 'e' else ('0' if x == '0' else '1+')
bold = lambda x: x in ('2', '3')
if __name__ == '__main__':
    got, br = {}, []
    for b in range(1, max(v['batch'] for v in slots.values()) + 1):
        for l in open(N / 'out' / f'b{b:02d}.tsv'):
            if not l.strip(): continue
            r = (l.rstrip('\n').split('\t') + [''] * 8)[:8]; s = slots[r[0]]
            if s['role'] == 'new': got.setdefault(s['key'], []).append(r)
            elif s['role'] == 'bridge': br.append((r[1], final[s['id']]['leap']))
    dbl = {k: v for k, v in got.items() if len(v) == 2}; out = []
    for name, f in (('сдвиг да/нет', lambda r: sh(r[1])), ('балл', lambda r: r[1]), ('механизм', lambda r: r[2]), ('смелый (≥2)', lambda r: bold(r[1]))):
        po, k = kappa([f(v[0]) for v in dbl.values()], [f(v[1]) for v in dbl.values()]); out.append(f'двойные (n={len(dbl)}) {name:14} {100*po:.1f}%  κ {k:.2f}')
    po, k = kappa([sh(a) for a, b in br], [sh(b) for a, b in br]); out.append(f'мост с переписью (n={len(br)}): сдвиг да/нет {100*po:.1f}%  κ {k:.2f}')
    adj = {k: v for k, v in dbl.items() if sh(v[0][1]) != sh(v[1][1]) or bold(v[0][1]) != bold(v[1][1])}
    json.dump({k: v[0] for k, v in got.items() if k not in adj}, open(N / 'merged.json', 'w'), ensure_ascii=False)
    json.dump(adj, open(N / 'adjudicate.json', 'w'), ensure_ascii=False)
    out.append(f'всего {len(got)}, к сверке {len(adj)}')
    (N / 'agreement.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
