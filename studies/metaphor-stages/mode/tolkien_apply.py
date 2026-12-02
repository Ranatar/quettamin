"""Accepted and to-check candidates -> quettamar data/unexpected.json, each at the end of its section.
Two pairs are merged into one entry (the beech from 'point' in Qenya and Gnomish; the pivot that became a pale in
the primitive form and in Quenya); K077 is dropped (K085 says it). -> mode/tolkien/added.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, glob
import xml.etree.ElementTree as ET
from pathlib import Path
A = MODE / 'tolkien'; Q = QUETTAMAR / 'data'
MERGE = {
    ('K025', 'K041'): {'kind': 'shift', 'ru': 'Бук — от «острия»: в «Qenya Lexicon» ᴱQ. neldor «бук» стоит под ранним корнем ᴱ√NELE «остриё, точка» рядом с nele «зуб» и nelt «угол», и гномское G. deldron «бук» почти наверняка восходит к усиленной форме ndel- того же корня; быть может, по острым трёхгранным орешкам — объяснения Толкин не дал, а позже neldor стал «трёхствольным» деревом от корня «три» (QL/65; GL/30).',
                       'en': 'The beech from a “point”: in the Qenya Lexicon ᴱQ. neldor “beech” stands under the early root ᴱ√NELE “point” beside nele “tooth” and nelt “corner”, and Gnomish G. deldron “beech” almost certainly goes back to a strengthened ndel- of the same root; perhaps for its sharp three-edged nuts, though Tolkien gave no explanation, and later neldor became the “three-trunked” tree from the root for “three” (QL/65; GL/30).'},
    ('K116', 'K101'): {'kind': 'drift', 'ru': 'Ось стала частоколом: ᴱQ. и ᴹQ. peltas, как и ᴹ✶peltakse, — «ось, шкворень» (в «Qenya Lexicon» из PELE² и taks- «гвоздь»), а поздние ✶peltakse и Q. peltas — «ограда из вбитых кольев, пале»: Толкин отнял у √PEL смысл «вращаться», оставив «край, предел, изгородь» (QL/73; Ety/PEL; PE17/65).',
                       'en': 'A pivot became a palisade: ᴱQ. and ᴹQ. peltas, like ᴹ✶peltakse, mean “pivot” (in the Qenya Lexicon from PELE² and taks- “nail”), while late ✶peltakse and Q. peltas are a “fence of fixed stakes, a pale”: Tolkien took “revolve” away from √PEL, leaving “edge, limit, fence” (QL/73; Ety/PEL; PE17/65).'},
}
DROP = {'K077'}
if __name__ == '__main__':
    R = {r['cand']: r for f in sorted(glob.glob(str(A / 'out' / '*.jsonl'))) for l in open(f) if l.strip() for r in [json.loads(l)]}
    keep = [r for c, r in R.items() if r['decision'] != 'отклонить' and c not in DROP]
    merged = {c for pair in MERGE for c in pair}; new = []
    for r in keep:
        if r['cand'] in merged: continue
        new.append({'kind': r['kind'], 'ids': r['ids'], 'ru': r['ru'], 'en': r['en'], 'cand': r['cand']})
    for pair, e in MERGE.items():
        ids = list(dict.fromkeys(i for c in pair for i in R[c]['ids']))
        new.append({'kind': e['kind'], 'ids': ids, 'ru': e['ru'], 'en': e['en'], 'cand': '+'.join(pair)})
    pages = {w.get('page-id') for w in ET.parse(__import__('lzma').open(SOURCE_XML)).getroot().iter('word')}
    bad = [(e['cand'], i) for e in new for i in e['ids'] if i not in pages]; assert not bad, bad
    U = json.load(open(Q / 'unexpected.json')); E = U['entries']
    have = {(e['kind'], tuple(e['ids'])) for e in E}; assert not any((e['kind'], tuple(e['ids'])) in have for e in new)
    order = ['shift', 'drift', 'named', 'converge', 'homophone', 'check']
    out = []
    for k in order:
        out += [e for e in E if e['kind'] == k] + [{x: e[x] for x in ('kind', 'ids', 'ru', 'en')} for e in new if e['kind'] == k]
    assert len(out) == len(E) + len(new)
    U['entries'] = out
    json.dump(U, open(Q / 'unexpected.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(new, open(A / 'added.json', 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(E), '+', len(new), '=', len(out), Counter(e['kind'] for e in new))
