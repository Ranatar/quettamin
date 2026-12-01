"""Shared text helpers: conception of a language, content words of a gloss, a gloss without «(lit.)»."""
import re
E = {'ep', 'eq', 'g', 'en', 'et', 'eilk'}; M = {'mp', 'maq', 'mq', 'lin', 'on', 'n', 'mt', 'ilk', 'dan', 'lem', 'tal'}; N = {'np', 'nq', 'ns'}
stage = lambda l: 'E' if l in E else 'M' if l in M else 'N' if l in N else 'L'
SKIP = {'phrase', 'text', 'grammar', 'phoneme', 'phonetics', 'phonetic-rule', 'phonetic-group', 'suf', 'pref', 'infix'}
STOP = set('a an the of to in or and be is as by for with from on at it its one that which very out up down off over into'.split())
def stem(t): return re.sub(r'(ing|ed|es|s|ness|er|ly)$', '', t)
def toks(s): return {stem(t) for t in re.findall(r'[a-z]+', re.sub(r'\(lit\.\).*|\[.*?\]', ' ', s.lower())) if t not in STOP and len(t) > 2}
def clean(g): return re.split(r',?\s*\*?\(lit\.\)', g)[0].strip(' ,;')
