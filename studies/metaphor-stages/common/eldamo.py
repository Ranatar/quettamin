"""Eldamo 0.8.14 parsed once: the word tree, lookups by page id and by (language, form), nesting (a word's
precursors are nested inside it), root finding, and the packet printer used to check candidates."""
import lzma, re, xml.etree.ElementTree as ET
from collections import defaultdict
from paths import SOURCE_XML
from text import clean
root = ET.parse(lzma.open(SOURCE_XML)).getroot()
byid, byLV, parent = {}, defaultdict(list), {}
for w in root.iter('word'):
    byid[w.get('page-id')] = w; byLV[(w.get('l'), w.get('v'))].append(w)
    for c in w.findall('word'): parent[c.get('page-id')] = w.get('page-id')
def top(i): return top(parent[i]) if i in parent else i
isroot = lambda w: (w.get('speech') or '').startswith('root')
def res(x): return byLV.get((x.get('l'), x.get('v')), [])[:1]
def find_root(w, d=0):
    if d > 5: return None
    for x in w.findall('deriv'):
        for c in res(x):
            if isroot(c): return c
            r = find_root(c, d + 1)
            if r is not None: return r
    return None
def base(w):
    els = [c for x in w.findall('element') for c in res(x) if c.get('gloss')]
    els = list({c.get('page-id'): c for c in els}.values())
    r = find_root(w)
    return els, r
def desc(c): return f"{c.get('v')} «{clean(c.get('gloss') or '')}»"
def proper(w): return (w.get('v') or '')[:1].isupper() or (w.get('speech') or '').endswith('-name')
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
