"""Packets for checking the candidates before they go into 01-sample/data/unexpected.json of quettamar: every page of a
candidate with its Eldamo entry (form, gloss, sources with pages, derivations, elements, nested precursors, full
notes). Shift candidates: 02-census/candidates.tsv; drift candidates: drift dist>=2 / reversals missing from the mode.
-> mode/tolkien/packets/pNN.txt (12 candidates each), mode/tolkien/cands.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, re, csv
import xml.etree.ElementTree as ET
from pathlib import Path
A = MODE / 'tolkien'
XML = QUETTAMAR / 'data' / 'eldamo-data.xml'
LAB = {'p': '✶', 'mp': 'ᴹ✶', 'ep': 'ᴱ✶', 'q': 'Q.', 'mq': 'ᴹQ.', 'eq': 'ᴱQ.', 'aq': 'AQ.', 'maq': 'ᴹAQ.', 's': 'S.', 'n': 'N.', 'g': 'G.',
       'en': 'ᴱN.', 'on': 'ON.', 'os': 'OS.', 'at': 'AT.', 'ilk': 'Ilk.', 'dan': 'Dan.', 'mt': 'ᴹT.', 't': 'T.', 'et': 'ᴱT.', 'ad': 'Adû.',
       'nq': 'ᴺQ.', 'ns': 'ᴺS.', 'np': 'ᴺ✶', 'lem': 'Lem.', 'tal': 'Tal.', 'lin': 'Lin.', 'eilk': 'ᴱIlk.', 'kh': 'Kh.', 'van': 'Van.'}
def text(el):
    return re.sub(r'\s+', ' ', ''.join(el.itertext())).strip() if el is not None else ''
def label(w):
    l = w.get('l'); root = w.get('speech') == 'root'
    if root: return {'p': '√', 'mp': 'ᴹ√', 'ep': 'ᴱ√'}.get(l, LAB.get(l, l) + ' √') + w.get('v')
    return f"{LAB.get(l, l + '.')} {w.get('v')}"
def describe(w, depth=0):
    refs = sorted({r.get('source') for r in w.findall('ref') if r.get('source')})
    out = [f"{'  ' * depth}[{w.get('page-id')}] {label(w)} «{w.get('gloss') or ''}»" + (f" ({w.get('speech')})" if w.get('speech') else '')]
    out.append(f"{'  ' * depth}  источники: {', '.join(refs[:12])}{' …' if len(refs) > 12 else ''}")
    for tag, name in (('deriv', 'от'), ('element', 'элементы'), ('before', 'прежде'), ('see', 'см.')):
        xs = [f"{LAB.get(x.get('l'), x.get('l'))} {x.get('v')}" for x in w.findall(tag)]
        if xs: out.append(f"{'  ' * depth}  {name}: {', '.join(xs)}")
    n = text(w.find('notes'))
    if n: out.append(f"{'  ' * depth}  заметка Eldamo (Пол Штрак): {n[:1800]}{' …' if len(n) > 1800 else ''}")
    for c in w.findall('word'): out += describe(c, depth + 1)
    return out
if __name__ == '__main__':
    root = ET.parse(XML).getroot(); byid = {}; parent = {}
    for w in root.iter('word'):
        byid[w.get('page-id')] = w
        for c in w.findall('word'): parent[c.get('page-id')] = w.get('page-id')
    top = lambda i: top(parent[i]) if i in parent else i
    cands = []
    for r in csv.DictReader(open(CENSUS / 'candidates.tsv'), delimiter='\t'):
        w = byid[r['page_id']]; ids = [r['page_id']]
        for tag in ('deriv', 'element'):
            for x in w.findall(tag):
                hit = [k for k, v in byid.items() if v.get('l') == x.get('l') and v.get('v') == x.get('v')]
                ids += hit[:1]
        cands.append({'src': 'сдвиг', 'ids': list(dict.fromkeys(ids)), 'note': f"разметка: балл {r['leap']}, механизм {r['mech']}, мотив: {r['motive']}"})
    items = {i['card']: i for i in json.load(open(DRIFT / 'items.json'))}
    U = json.load(open(XML.parent / 'unexpected.json'))['entries']; inAny = {i for e in U for i in e['ids']}
    seen = {}
    for r in json.load(open(DRIFT / 'rows.json')):
        if r['cls'] != 'shift' or not (r['dist'] in '23' or r['rel'] == 'opp'): continue
        e, l = items[r['card']]['early'], items[r['card']]['late']
        if e['id'] in inAny or l['id'] in inAny: continue
        t = top(l['id']); note = f"разметка: {r['rel']} {r['dist']}, мотив: {r['motive']} ({label(byid[e['id']])} → {label(byid[l['id']])})"
        if t in seen: seen[t]['note'] += '; ' + note; continue
        seen[t] = {'src': 'смена значения', 'ids': [t], 'note': note}; cands.append(seen[t])
    for k, c in enumerate(cands, 1): c['cand'] = f'K{k:03d}'
    json.dump(cands, open(A / 'cands.json', 'w'), ensure_ascii=False, indent=0)
    (A / 'packets').mkdir(exist_ok=True)
    for b in range(0, len(cands), 12):
        txt = []
        for c in cands[b:b + 12]:
            txt.append(f"=== {c['cand']} — кандидат в раздел «{c['src']}»; {c['note']}")
            for i in c['ids']: txt += describe(byid[i])
            txt.append('')
        (A / 'packets' / f'p{b // 12 + 1:02d}.txt').write_text('\n'.join(txt))
    print(len(cands), 'кандидатов,', -(-len(cands) // 12), 'пакетов')
