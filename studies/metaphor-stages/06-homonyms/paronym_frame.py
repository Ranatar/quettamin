"""Phonetic paronyms: two words of one language that differ in one sound, where that pair of sounds is linked by
a sound law of the same conception (either direction), as Quettamin extracted them (branches/*/data/rules.json:
the «[x] became [y]» of the rule names and the literal pairs of pairs.json). Different meaning, not the same root
or nest, no names, no rejected forms. -> 06-homonyms/paronyms.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, re, unicodedata
from collections import defaultdict, Counter
from pathlib import Path
from text import stage, toks, clean
from eldamo import root, find_root, parent
from hom_frame import SKIP

ERA = {'early': {'ep', 'eq', 'g', 'en', 'eilk', 'et'}, 'middle': {'mp', 'maq', 'mq', 'on', 'n', 'ilk', 'dan', 'mt', 'lem', 'tal', 'lin'},
       'late': {'p', 'aq', 'q', 'os', 's', 'at', 't', 'ad'}}
ERA_OF = {l: e for e, ls in ERA.items() for l in ls}
PH = [('kʰ', 'x'), ('tʰ', 'þ'), ('pʰ', 'f'), ('ð', 'ð'), ('ŋ', 'ŋ'), ('ɣ', 'ɣ'), ('β', 'v'), ('ʒ', 'z'), ('j', 'y'), ('ɸ', 'f')]
def ph_norm(s):
    s = unicodedata.normalize('NFD', s)
    for a, b in PH: s = s.replace(unicodedata.normalize('NFD', a), b)
    return ''.join(c for c in s if not unicodedata.combining(c) and c not in 'ːˑ').lower()
DIG = [('qu', 'kw'), ('th', 'þ'), ('dh', 'ð'), ('ch', 'x'), ('ph', 'f'), ('ng', 'ŋ'), ('hw', 'ʍ'), ('lh', 'ɬ'), ('rh', 'ʀ'), ('c', 'k'), ('x', 'ks'), ('j', 'y')]
def orth(v):
    v = re.sub(r'[¹²³⁴⁵⁶⁷⁸⁹⁰]', '', v or ''); v = unicodedata.normalize('NFD', v)
    v = ''.join(c for c in v if not unicodedata.combining(c)).lower(); v = re.sub(r'[^a-zþðŋ]', '', v)
    for a, b in DIG: v = v.replace(a, b)
    return v
def sound_pairs():
    sp = defaultdict(set)   # era -> {frozenset(x, y)}
    for b in ('quenya', 'sindarin'):
        for r in json.load(open(REPO / 'branches' / b / 'data' / 'rules.json')):
            for x, y in re.findall(r'\[([^\]]+)\][^\[]*?became \[([^\]]+)\]', r['name']):
                x, y = ph_norm(x), ph_norm(y)
                if len(x) == 1 and len(y) == 1 and x != y: sp[r['era']].add(frozenset((x, y)))
        for p in json.load(open(REPO / 'branches' / b / 'data' / 'pairs.json')):
            if p['kind'] != 'literal': continue
            a, c = ph_norm(p['a']), ph_norm(p['b'])
            if len(a) == len(c):
                d = [(u, v) for u, v in zip(a, c) if u != v]
                if len(d) == 1: sp[p['era']].add(frozenset(d[0]))
    return sp
if __name__ == '__main__':
    SP = sound_pairs(); print({e: len(v) for e, v in SP.items()})
    print('примеры (поздн.):', sorted(''.join(sorted(s)) for s in SP['late'])[:60])
    def top(i): return top(parent[i]) if i in parent else i
    by = defaultdict(list)
    for w in root.iter('word'):
        l = w.get('l'); sp = w.get('speech') or ''
        if l not in ERA_OF or stage(l) == 'N' or sp in SKIP or sp.startswith('root') or not w.get('gloss') or 'unglossed' in w.get('gloss'): continue
        if (w.get('v') or '')[:1].isupper() or sp.endswith('-name') or set(w.get('mark') or '') & set('-|?'): continue
        f = orth(w.get('v'))
        if len(f) < 3: continue
        r = find_root(w)
        by[l].append(dict(id=w.get('page-id'), l=l, v=w.get('v'), f=f, gloss=clean(w.get('gloss')), g=toks(clean(w.get('gloss'))),
                          root=r.get('page-id') if r is not None else None, rootgloss=clean(r.get('gloss') or '') if r is not None else '', top=top(w.get('page-id'))))
    out = []
    for l, ws in by.items():
        idx = defaultdict(list); era = ERA_OF[l]
        for k, x in enumerate(ws):
            for i in range(len(x['f'])): idx[(len(x['f']), i, x['f'][:i] + '*' + x['f'][i + 1:])].append(k)
        for (n, i, _), ks in idx.items():
            for a in ks:
                for b in ks:
                    if a >= b: continue
                    x, y = ws[a], ws[b]; s = frozenset((x['f'][i], y['f'][i]))
                    if len(s) < 2 or s not in SP[era]: continue
                    if x['top'] == y['top'] or x['g'] & y['g'] or (x['root'] and x['root'] == y['root']): continue
                    out.append(dict(type='paronym', era=era, pos=i, sounds=''.join(sorted(s)), a=x, b=y))
    for o in out:
        for s in ('a', 'b'): o[s].pop('g', None)
    json.dump(out, open(HOM / 'paronyms.json', 'w'), ensure_ascii=False)
    print(len(out), Counter(o['era'] for o in out), Counter(o['sounds'] for o in out).most_common(20))
    print('длина ≥5:', sum(len(o['a']['f']) >= 5 for o in out), '| оба с корнем:', sum(bool(o['a']['root'] and o['b']['root']) for o in out))
