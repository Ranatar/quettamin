"""The lists of Eldamo's vocabulary pages, for the graph of origins (shared/graph_page.py).

The page of the graph groups the words by Eldamo's lists, not by Quettamin's branches: a word of the
ᴺQ., ᴺS. or ᴺ✶ list (vocabulary-index.xq, id=nq/ns/np), a deprecated one (deprecation-index.xq), a form of
another conception merged into one of them, a name, or another word outside the lists; the roots of the
roots-np list (root-index.xq). This module says which, with the marks Eldamo prints beside them (⚠️ and
its reasons, the Neo-Quenya spelling, the language in brackets of a root, what to use instead) and how
many words of the lists come from each root. It reads the XML only; nothing outside the graph uses it.
"""
from __future__ import annotations

import re
import unicodedata

from .source import root

GROUPS = {
    'nq': {'langs': ('nq', 'q', 'mq', 'eq'), 'extra': ('aq', 'maq', 'van')},
    'ns': {'langs': ('ns', 's', 'n', 'en', 'g'), 'extra': ('at', 'os', 'on', 'norths')},
    'np': {'langs': ('np', 'p', 'mp', 'ep'), 'extra': ()},
}
# 'extra': the languages of the branch that no list of Eldamo has: their words are other words outside the lists
FILTERED_LANGS = ('eq', 'en', 'g', 'ep')      # the vocabulary pages leave the early languages out
PRIMITIVE = ('p', 'mp', 'ep', 'np')
WORD_EARLY = ('ep', 'en', 'eq', 'g')


class Lists:
    def __init__(self, W):
        self.W = W
        self.parent = {c: p for p in root().iter() for c in p}
        self.words = [w for w in root().iter('word') if w.get('page-id')]
        self.by_id = {w.get('page-id'): w for w in self.words}

    # -- Eldamo's lookups: the language and the part of speech a nested word inherits
    def lang(self, el):
        while el is not None:
            if el.get('l'):
                return el.get('l')
            el = self.parent.get(el)
        return None

    def speech(self, el):
        while el is not None:
            if el.get('speech'):
                return el.get('speech')
            el = self.parent.get(el)
        return None

    def get_word(self, el, context):
        """c:get-word: the pages an <element>, <deprecated>, <see>... names."""
        return [self.by_id[i] for i in self.W.get_word(el, self.lang(context)) if i in self.by_id]

    def is_root(self, w) -> bool:
        if w.get('speech') == 'root':
            return True
        letters = re.sub(r'[^\w]|[\d_¹²³⁴⁵⁶⁷⁸⁹⁰]', '', w.get('v') or '')
        return self.lang(w) in PRIMITIVE and bool(letters) and letters.isupper()

    def _ordinary(self, w) -> bool:
        sp = self.speech(w) or ''
        return not (sp.endswith('-name') or sp in ('text', 'phrase', 'grammar', 'root') or sp.startswith('phone'))

    # -- the kinds of word records, in the order the lists give them
    def kinds(self) -> list:
        """[(page id, group, kind)], kind: listed, deprecated, other, name, merged; a page can be in
        several groups (a form merged into words of two lists), the last one standing."""
        out = []
        for g, spec in GROUPS.items():
            langs, extra = spec['langs'], spec['extra']
            listed, deprecated, other, names = [], [], [], []
            for w in self.words:
                lang = self.lang(w)
                if lang not in langs + extra or w.find('combine') is not None:
                    continue
                dep = w.find('deprecated') is not None
                if lang in langs and self._ordinary(w):
                    m = w.get('mark') or ''
                    if dep:
                        if not self.is_root(w):
                            deprecated.append(w)
                        continue
                    if (w.find('see') is None and w.get('gloss') != '[unglossed]' and lang not in FILTERED_LANGS
                            and '-' not in m and '|' not in m):
                        listed.append(w)
                        continue
            taken = {w.get('page-id') for w in listed + deprecated}
            for w in self.words:
                lang = self.lang(w)
                if lang not in langs + extra or w.find('combine') is not None or self.is_root(w):
                    continue
                if w.get('page-id') in taken:
                    continue
                if (self.speech(w) or '').endswith('-name'):
                    names.append(w)
                    continue
                if w.find('deprecated') is not None and lang not in extra:
                    continue
                if self._ordinary(w):
                    other.append(w)
            heads = {w.get('page-id') for w in listed + deprecated + other + names}
            merged, seen, todo = [], set(heads), list(heads)
            while todo:
                for x in self.W.merged_into(todo.pop()):
                    if x not in seen and x in self.by_id:
                        seen.add(x)
                        todo.append(x)
                        if not self.is_root(self.by_id[x]):
                            merged.append(self.by_id[x])
            for kind, ws in (('listed', listed), ('deprecated', deprecated), ('other', other), ('name', names),
                             ('merged', merged)):
                out += [(w.get('page-id'), g, kind) for w in ws]
        return out

    # -- Eldamo's ⚠️
    def warnings(self, w, early=('ep',)) -> tuple:
        """root-index.xq (early: ᴱ√) and the vocabulary and deprecation pages (early: ᴱ✶, ᴱN., ᴱQ., G.):
        deprecated (itself or the word its <see> names), deleted (|), rejected (-), doubtful (‽),
        unglossed (without a neo gloss), early; and the <deprecated> links."""
        out = []
        dep = list(w.findall('deprecated'))
        for sv in w.findall('see'):
            for x in self.get_word(sv, w):
                dep += x.findall('deprecated')
        if dep:
            out.append('deprecated')
        m = w.get('mark') or ''
        if '|' in m:
            out.append('deleted')
        if '-' in m:
            out.append('rejected')
        if '‽' in m:
            out.append('doubtful')
        if w.get('gloss') == '[unglossed]' and not w.get('ngloss'):
            out.append('unglossed')
        if self.lang(w) in early:
            out.append('early')
        return out, dep

    def root_alt_lang(self, w):
        """root-index.xq: a root without references shows in brackets the language of its first nested word."""
        if w.find('ref') is not None:
            return None
        first = next((c for c in w if c.tag == 'word'), None)
        return first.get('l') if first is not None and first.get('l') else None

    def in_list(self, w) -> bool:
        """A root of roots-np (root-index.xq): of a primitive language, speech="root", without <combine>."""
        return self.lang(w) in PRIMITIVE and w.find('combine') is None and w.get('speech') == 'root'

    def merged_chain(self, pid) -> list:
        """The pages a page is merged into by <combine>, nearest first."""
        out, seen = [], {pid}
        while True:
            w = self.by_id.get(pid)
            c = w.find('combine') if w is not None else None
            t = self.get_word(c, w)[:1] if c is not None else []
            if not t or t[0].get('page-id') in seen:
                return out
            pid = t[0].get('page-id')
            seen.add(pid)
            out.append(pid)


def _deleted(mark) -> bool:
    return '-' in (mark or '')


def _norm(s: str) -> str:
    """A form compared with another: lower case, without diacritics, homonym numbers, √ ✶ * ! ^ # † ( ) - and spaces."""
    s = unicodedata.normalize('NFD', (s or '').lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r'[¹²³⁴⁵⁶⁷⁸⁹⁰√✶*!^#†()\-\s]', '', s)


def written(W, parent: str, child: str, rel: str) -> list:
    """How the parent's references write its link to the child, as the card shows it ("written"): for a
    derivation, [source, [the form as the source gives it, the intermediate forms (<deriv v i1 i2 i3>, i1
    nearest the primitive form), the reference's own form]]; for an element, [source, [the element in the
    source's spelling, the reference's form]]; only where the source's form is not the page's own (but for
    case, diacritics, a homonym number) or there are forms between. References of inflected forms (plurals,
    cases) and references Tolkien struck out are left out."""
    pw, cw = W.by_id.get(parent), W.by_id.get(child)
    if pw is None or cw is None:
        return []
    live = lambda el: not _deleted(el.get('mark')) or _deleted(pw.get('mark'))
    out = []
    for r in pw.findall('ref'):
        hit = W.ref(r.get('source'))
        if hit is None or hit[1] is not r or not live(r) or r.find('inflect') is not None:
            continue
        for x in r.findall(rel) if rel in ('deriv', 'element') else ():
            if not live(x):
                continue
            target = W.ref(x.get('source'))
            if rel == 'deriv':
                same = (target is not None and target[0] == child) or (target is None and x.get('v') == cw.get('v'))
                inter = [x.get(k) for k in ('i1', 'i2', 'i3') if x.get(k)]
            else:
                same, inter = target is not None and target[0] == child, []
            if not same:
                continue
            if _norm(x.get('v')) != _norm(cw.get('v')) or inter:
                rec = [r.get('source'), [x.get('v'), *inter, r.get('v')]]
                if rec not in out:
                    out.append(rec)
    return out


def normalize_spelling(v: str) -> str:
    """c:normalize-spelling (common.xq): the spelling of the Neo-Quenya list."""
    v1 = v.replace('q', 'qu').replace('quu', 'qu').replace('ks', 'x').replace('k', 'c')
    v2 = v1.replace('oa', 'öa').replace('ea', 'ëa')
    if v2 in ('nye', 'lye', 'tye') or len(re.sub('[¹²³⁴]', '', v2)) < 3:
        return v2
    m = re.match(r'^(.*)e(\)|¹|²|³|⁴)?$', v2)
    if m:
        return m.group(1) + 'ë' + (m.group(2) or '')
    return v2
