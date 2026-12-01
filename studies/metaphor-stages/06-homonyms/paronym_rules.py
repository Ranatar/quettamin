"""Phonetic paronyms, strict: the one-sound difference between the two words is what a sound law of the
word's own language (not the primitive stages) does in that very place — applying the law, in its context, to
one word gives the other (or the other way round). Quettamin's own rule interpreter and orthography.
-> 06-homonyms/paronyms_rules.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(REPO))
from shared.interpreter import compile_rule, apply_rule, canonical, normalize_word
from shared.orthography import to_phonetic
OWN = {'q': ('quenya', {'q', 'aq'}), 'mq': ('quenya', {'mq', 'maq'}), 'eq': ('quenya', {'eq'}),
       's': ('sindarin', {'s', 'os'}), 'n': ('sindarin', {'n', 'on'}), 'g': ('sindarin', {'g'})}
def ph(form, fam): return ''.join(canonical(p) for p in normalize_word(to_phonetic(form, fam))[0])
if __name__ == '__main__':
    rules = defaultdict(list)
    for b in ('quenya', 'sindarin'):
        for r in json.load(open(REPO / 'branches' / b / 'data' / 'rules.json')):
            if r.get('formula') and r['formula'].get('from') and r['formula'].get('to') is not None:
                try: rules[r['lang']].append((r['name'], compile_rule(r['formula']['from'], r['formula']['to'])))
                except Exception: pass
    P = json.load(open(HOM / 'paronyms.json')); out = []; cnt = Counter()
    for p in P:
        l = p['a']['l']
        if l not in OWN: continue
        fam, langs = OWN[l]; A, B = ph(p['a']['v'], fam), ph(p['b']['v'], fam); hit = None
        for lang in langs:
            for name, rule in rules[lang]:
                for x, y in ((p['a']['v'], B), (p['b']['v'], A)):
                    try: res = apply_rule(rule, to_phonetic(x, fam))
                    except Exception: continue
                    got = {''.join(canonical(q) for q in normalize_word(f)[0]) for f in res.get('single_site', set()) | res.get('all_sites', set())}
                    if y in got: hit = name; break
                if hit: break
            if hit: break
        cnt[(l, bool(hit))] += 1
        if hit: out.append(p | {'rule': hit})
    json.dump(out, open(HOM / 'paronyms_rules.json', 'w'), ensure_ascii=False)
    print(len(out), sorted(cnt.items())); print(Counter(o['rule'] for o in out).most_common(15))
    for o in out[:25]: print(' ', o['a']['l'], o['a']['v'], f"«{o['a']['gloss'][:25]}»", '~', o['b']['v'], f"«{o['b']['gloss'][:25]}»", '|', o['rule'][:60])
