"""Packets for the neo candidates for the unexpected-etymology list: neo words (coined or re-etymologized) scored 2–3,
or 1 as an image compound (img), and the two strongest re-glossings; none already in the list.
-> mode/neo/cands.json, mode/neo/packets/pNN.txt, mode/neo/style_neo.md"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
import xml.etree.ElementTree as ET
from pathlib import Path
from tolkien_packets import describe, label, XML
C = MODE / 'neo'
if __name__ == '__main__':
    root = ET.parse(XML).getroot(); byid = {w.get('page-id'): w for w in root.iter('word')}
    byLV = {}
    for w in root.iter('word'): byLV.setdefault((w.get('l'), w.get('v')), w)
    U = json.load(open(XML.parent / 'unexpected.json'))['entries']; inAny = {i for e in U for i in e['ids']}
    R = [r for r in json.load(open(NEO / 'final.json')) if r['type'] != 'tolkien' and r['id'] not in inAny
         and (r['leap'] in ('2', '3') or (r['leap'] == '1' and r['mech'] == 'img'))]
    seen, cands = set(), []
    for r in sorted(R, key=lambda r: (-int(r['leap']), r['v'])):
        if r['id'] in seen: continue
        seen.add(r['id']); w = byid[r['id']]; ids = [r['id']]
        for x in w.findall('element') + w.findall('deriv'):
            c = byLV.get((x.get('l'), x.get('v')))
            if c is not None: ids.append(c.get('page-id'))
        cands.append({'ids': list(dict.fromkeys(ids)), 'note': f"разметка: балл {r['leap']}, механизм {r['mech']}, мотив: {r['motive']}; "
                      f"{'сочинено' if r['type'] == 'coined' else 'неологизировано с новой этимологией'}"})
    G = json.load(open(NEO / 'regloss_final.json'))
    for c in ('N005', 'N048'):
        w = byid[G[c]['id']]; a = G[c]['ann']
        cands.append({'ids': [G[c]['id']], 'note': f"смена значения при неологизации: {a[1]} {a[2]}, мотив: {a[7]} (сравни вложенную форму Толкина)"})
    for k, c in enumerate(cands, 1): c['cand'] = f'Z{k:03d}'
    C.mkdir(parents=True, exist_ok=True); (C / 'packets').mkdir(exist_ok=True); (C / 'out').mkdir(exist_ok=True)
    json.dump(cands, open(C / 'cands.json', 'w'), ensure_ascii=False, indent=0)
    for b in range(0, len(cands), 12):
        txt = []
        for c in cands[b:b + 12]:
            txt.append(f"=== {c['cand']} — {c['note']}")
            for i in c['ids']: txt += describe(byid[i])
            txt.append('')
        (C / 'packets' / f'p{b // 12 + 1:02d}.txt').write_text('\n'.join(txt))
    rnd = random.Random(6); out = ['# Образцы записей о нео-словах, уже стоящих в списке', '']
    neo = [e for e in U if any(byid[i].get('l') in ('nq', 'ns', 'np') for i in e['ids'] if i in byid)]
    for e in rnd.sample([e for e in neo if e['kind'] == 'named'], 14) + rnd.sample([e for e in neo if e['kind'] == 'shift'], 6):
        out.append(f"- {e['kind']}; ids: " + ', '.join(f"{label(byid[i])} [{i}]" for i in e['ids'])); out.append(f"  ru: {e['ru']}"); out.append(f"  en: {e['en']}")
    (C / 'style_neo.md').write_text('\n'.join(out) + '\n')
    print(len(cands), 'кандидатов', -(-len(cands) // 12), 'пакетов')
