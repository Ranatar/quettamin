"""app/graph.html: the graph of origins -- words, primitive forms and roots of both branches,
linked from the origin to what comes from it.

The page is the graph of neo-roots (graph_template.html, graph_messages.json: an interactive d3 page
by the author of neo-roots, Ranatar/quettamar, copied unchanged), filled with Quettamin's data in its
form: nodes are Eldamo pages, keyed by page id; edges go from the origin to what comes from it (root
-> primitive form -> word) with the relation: deriv, element, combine, see, deprecated, cognate (the
paths from each word to its roots, shared/lexicon.py) and merged, filed, rootderiv (the index of
roots, shared/root_index.py); the words are grouped by Eldamo's lists (shared/graph_lists.py). d3 is
embedded (app/vendor/d3.min.js, ISC licence), so the page works without a network, as the rest of
Quettamin does.
"""
from __future__ import annotations

import json

from . import root_index
from .languages import BRANCHES, languages
from .io import embed_json, write_text
from .source import ROOT, meta

APP = ROOT / 'app'
# 'instead': a deprecated word -> what Eldamo suggests instead (not a link of origin)
# 'cognates': the cognates Eldamo gives a word (comparison, not origin; one link per pair, no arrow)
RELS = ['deriv', 'element', 'combine', 'see', 'deprecated', 'cognate', 'merged', 'filed', 'rootderiv', 'instead',
        'cognates']
KINDS = ['word', 'form', 'protoform', 'root']
WARN = ['deprecated', 'deleted', 'rejected', 'doubtful', 'unglossed', 'early']
STEPS = {'e': 'element', 'd': 'deriv', 'c': 'combine', 's': 'see', 'x': 'deprecated', 'k': 'cognate',
         't': 'deriv'}      # t: a derivation only a reference Tolkien struck out gives (drawn 'st')
PRIMITIVE = ('p', 'mp', 'ep', 'np')
GROUP = {'quenya': 'nq', 'sindarin': 'ns'}
VIA_RULE = {'': 'deriv', 'element': 'element', 'source': 'intermediate', 'combine': 'combine', 'see': 'see',
            'deprecated': 'deprecated', 'cognate': 'cognate', 'struck': 'struck'}


def _rule(e: dict) -> str | None:
    """How the word's roots were found, in the terms of neo-roots (rule.* of the catalog)."""
    rs = e.get('roots') or []
    if not rs:
        return None
    if any(r.get('part') for r in rs):
        return 'elements'
    r = rs[0]
    if not r.get('via') and len(r.get('path') or []) > 1:
        return 'intermediate'
    return VIA_RULE.get(r.get('via', ''), 'deriv')


EARLY = {c for b in BRANCHES for c, l in languages(b).items() if l['era'] == 'early'} | {'en', 'eilk'}


def word_warnings(e: dict) -> list:
    """Eldamo's ⚠️ on a word, as neo-roots gives it (make_graph.py: warnings): deprecated, deleted
    (|), rejected (-), doubtful (‽), unglossed, early."""
    out = []
    if (e.get('links') or {}).get('deprecated'):
        out.append('deprecated')
    m = e.get('mark') or ''
    for sign, w in (('|', 'deleted'), ('-', 'rejected'), ('‽', 'doubtful')):
        if sign in m:
            out.append(w)
    if not e.get('gloss') or e.get('gloss') == '[unglossed]':
        out.append('unglossed')
    if e['lang'] in EARLY:
        out.append('early')
    return out


def _own(branches: dict):
    """The nodes and links of the graph: every word of both branches from the lexicon, with the paths to
    the roots it finds, and the pages those paths pass through; the index of roots (nodes, edges, the
    nodes on some word's way to a root, the lexicon entries). The marks by Eldamo's lists are _by_lists'."""
    from .lexicon import _derived_from, _gap, _is_root, _struck_groups, words
    W = words()
    lexicons = {b: d['lexicon'] for b, d in branches.items()}
    # the roots Tolkien rejected (mark '-', kept among the words outside the research) are roots of the
    # graph too, as in neo-roots: ᴹ√DAƷ filed under √DAY, √GALAB with its words, shown with their ⚠️
    roots = root_index.build({b: lex + [e for e in branches[b].get('outside') or [] if e.get('speech') == 'root']
                              for b, lex in lexicons.items()})
    nodes, edges = {}, {}
    entries = {}
    # the words outside the research (rejected by Tolkien, Early Noldorin) after the branch's own:
    # neo-roots' "other words with ⚠️", shown with their switch
    for b, lex in lexicons.items():
        for e in lex + (branches[b].get('outside') or []):
            if e.get('speech') == 'root' or e['id'] in entries:
                continue
            entries[e['id']] = e
            w = W.by_id.get(e['id'])
            into = [t for c in (w.findall('combine')[:1] if w is not None else ()) for t in W.get_word(c, e['lang'])[:1]]
            if w is not None and (_is_root(w) or any(_is_root(W.by_id[t]) for t in into)):
                # a primitive form written in capitals (ᴱ✶ƷAWAKA, ᴱ√OWO), or a page merged into a root (ᴹ✶-eye
                # into √EYE): a root of the graph
                nodes[e['id']] = {'f': e['form'], 'l': e['lang'], 'k': 'root'}
                if e.get('gloss'):
                    nodes[e['id']]['g'] = e['gloss']
                continue
            prim = e['lang'] in PRIMITIVE
            n = {'f': e['form'], 'l': e['lang'], 'k': 'protoform' if prim else 'word',
                 'grp': 'np' if prim else GROUP.get(b, 'nq')}
            if e.get('gloss'):
                n['g'] = e['gloss']
            if e.get('speech'):
                n['s'] = e['speech']
            r = _rule(e)
            if r:
                n['r'] = r
            if any(x.get('via') in ('deprecated', 'cognate', 'struck') for x in e.get('roots') or []):
                n['u'] = 1
            if e.get('alt_lang'):
                n['al'] = e['alt_lang']
            if e.get('alt_source'):
                n['as'] = [e['alt_source'].get('id') or '', e['alt_source']['form']]   # its base: ᴱQ. aiko for ᴺQ.[ᴱQ.] aico
            # x: 'd' a deprecated word (Eldamo suggests another instead), 'm' a form of another
            # conception merged into a word (shown under it on Eldamo's page)
            links = e.get('links') or {}
            if links.get('deprecated'):
                n['x'] = 'd'
            elif links.get('combine'):
                n['x'] = 'm'
            elif (e.get('speech') or '').endswith('name'):
                n['x'] = 'n'      # a name (Q. Tareldar), shown with its switch, as in neo-roots
            elif e.get('outside'):
                n['x'] = 'o'      # rejected by Tolkien or Early Noldorin: outside the vocabulary pages (⚠️)
            w = word_warnings(e)
            if w:
                n['wn'] = [WARN.index(x) for x in w]
            nodes[e['id']] = n
    for rid, r in roots.items():
        n = {'f': r['f'], 'l': r['l'], 'k': 'root'}
        if r.get('g'):
            n['g'] = r['g']
        n['rec'] = 1 if r.get('listed') and not r.get('w') else 0
        if r.get('w'):
            n['wn'] = [WARN.index(x) for x in r['w']]
        if r.get('al'):
            n['al'] = r['al']
        if not r.get('listed'):
            n['nl'] = 1
        if r.get('instead'):
            n['ins'] = r['instead']
        dc = sum(len(v) for v in (r.get('words') or {}).values())
        if dc:
            n['dc'] = dc
        nodes[rid] = n

    shortcut = {}

    struck = {}

    def page(i) -> bool:
        """A page met on a way to a root that is no entry of the branches (Ad. Umbar in Q. Umbardacil,
        Ilk. lind in N. merilin(n)): a node of its own, a form of its language."""
        if i in nodes:
            return True
        x = W.by_id.get(i)
        if x is None:
            return False
        kind = 'root' if _is_root(x) else 'protoform' if x.get('l') in PRIMITIVE else 'form'
        nodes[i] = {'f': x.get('v') or '?', 'l': x.get('l') or '', 'k': kind}
        if x.get('gloss'):
            nodes[i]['g'] = x.get('gloss')
        return True

    def edge(a, b, rel, written=None, sc=False, st=False):
        if a == b or not page(a) or not page(b):
            return
        key = (a, b, rel)
        shortcut[key] = shortcut.get(key, True) and sc
        struck[key] = struck.get(key, True) and st
        rec = edges.setdefault(key, {})
        for w in written or ():
            rec.setdefault('w', [])
            if w not in rec['w']:
                rec['w'].append(w)

    def written(parent: str, child: str) -> list:
        """How the parent's references write its derivation from the child."""
        p = entries.get(parent)
        return [[src, [v, *inter, p['form']]] for src, v, inter in (p.get('written') or {}).get(child, [])] if p else []

    in_tree = set()     # nodes some word's way to its roots passes through
    for wid, e in entries.items():
        recs = [[r.get('path') or []] + (r.get('more') or []) for r in (e.get('roots') or []) + (e.get('also') or [])]
        recs += [[g.get('path') or []] for g in e.get('root_gaps') or []]
        for paths in recs:
            for path in paths:
                # the root named directly beside a longer way to it from the same place
                sc = any(len(q) > len(path) and q[:len(path) - 1] == path[:-1] for q in paths)
                parent = wid
                for k, (step, nid) in enumerate(path):
                    in_tree.add(nid)
                    rel = STEPS.get(step, 'deriv')
                    edge(nid, parent, rel, written(parent, nid) if rel == 'deriv' and step != 't' else None,
                         sc=sc and k == len(path) - 1, st=step == 't')
                    parent = nid
    # the word's elements also when its roots come another way or it has none (neo-roots'
    # element_parts): ᴹQ. mir < ᴹ√MĪ/IMI with -r², Q. calima < √KAL with cal- and -ima, NQ. aialca =
    # ai(a)- + -lka; a root named both as an element and a derivation is drawn once
    # an element without a root goes on to the primitive form it derives from (lexicon._gap: Q. calima,
    # -ima < ✶-imā; S. adaneth, -eth < ✶-ittā)
    for wid, e in entries.items():
        for x in e.get('elements') or ():
            i = x.get('id')
            if i and (i, wid, 'deriv') not in edges:
                in_tree.add(i)
                edge(i, wid, 'element')
                if i in W.by_id and not _is_root(W.by_id[i]) and not (entries.get(i) or {}).get('roots'):
                    gap = _gap(W, i)
                    if len(gap['path']) > 1:
                        in_tree.add(gap['id'])
                        edge(gap['id'], i, 'deriv')
    # the derivations of references Tolkien struck out, beside the roots found another way (Eldamo's page
    # lists them): ᴹ√NEY -> ᴹQ. níte, ᴹ√KEM -> N. cennan; a link only they give is marked struck
    memo = {}
    for wid, e in entries.items():
        if not e.get('roots') or any(r.get('via') == 'struck' for r in e['roots']) or wid not in W.by_id:
            continue
        for g in _struck_groups(W, wid, memo):
            for r in g:
                for path in [r.get('path') or []] + (r.get('more') or []):
                    parent = wid
                    for step, nid in path:
                        in_tree.add(nid)
                        if (nid, parent, 'deriv') not in edges and (nid, parent, 'element') not in edges:
                            edge(nid, parent, 'deriv' if step in ('d', 't') else STEPS.get(step, 'deriv'), st=True)
                        parent = nid
    for wid, e in entries.items():
        links = e.get('links') or {}
        for t in links.get('combine', ())[:1]:
            if t.get('id') in entries:
                edge(wid, t['id'], 'combine')
        # what Eldamo suggests instead (deprecation-index.xq): the word's own <deprecated>, else that of the
        # word its <see> names (ᴱQ. anda, see ᴱQ. ande(a), deprecated for Q. anda)
        w = W.by_id.get(wid)
        if w is None:
            continue
        lang = w.get('l')
        deps = w.findall('deprecated') or [x for sv in w.findall('see') for t in W.get_word(sv, lang)[:1]
                                           for x in W.by_id[t].findall('deprecated')]
        ins = []
        for x in deps:
            for t in W.get_word(x, lang)[:1]:
                if t not in ins and page(t):
                    ins.append(t)
        merged = [t['id'] for t in links.get('combine', ())[:1]]
        for t in ins:
            if t not in merged:          # a form merged into the very word suggested instead is linked to it
                edge(wid, t, 'instead')
        if ins:
            nodes[wid]['ins'] = ins
    for i in in_tree:
        if i in nodes and nodes[i].get('x') in ('n', 'o'):
            nodes[i]['iv'] = 1      # a name on another's way to a root: shown without its switch
    # cognates (the Cognates section of Eldamo's page): one link per pair, from the smaller page id,
    # not where a cognate already gives a root; a word of a language of neither branch (T. pet-) is
    # drawn too, known only as someone's cognate (cg)
    # (all of Eldamo's section, as neo-roots: rejected cognates too, which are outside nodes now)
    for wid, e in entries.items():
        for xi in W.cognates(wid):
            if xi == wid:
                continue
            if xi not in nodes:
                x = W.by_id[xi]
                if x.get('l') == e['lang']:
                    continue
                nodes[xi] = {'f': x.get('v') or '?', 'l': x.get('l') or '', 'k': 'word', 'cg': 1}
                if x.get('gloss'):
                    nodes[xi]['g'] = x.get('gloss')
            if (xi, wid, 'cognate') in edges or (wid, xi, 'cognate') in edges:
                continue
            a, b = sorted((wid, xi), key=lambda v: (len(v), v))
            edge(a, b, 'cognates')
    # merged into a root: every page whose <combine> leads to it, at any remove, roots and words alike
    for rid in list(roots):
        todo, seen = [rid], {rid}
        while todo:
            for x in W.merged_into(todo.pop()):
                if x not in seen:
                    seen.add(x)
                    todo.append(x)
                    edge(x, rid, 'merged')
    # the forms merged into a word of the branches from a language of neither (Ilk. dim into NS. dim), with
    # what they derive from: Eldamo shows them on the word's page
    for wid in list(entries):
        for x in W.merged_into(wid):
            if x not in nodes and x in W.by_id and not _is_root(W.by_id[x]) and page(x):
                nodes[x]['x'] = 'm'
                for d in _derived_from(W, W.by_id[x], elements=False):
                    edge(d, x, 'deriv')
    # a word merged by <combine> into another word: the form of another conception (Eldamo shows it under it)
    for i in list(nodes):
        w = W.by_id.get(i)
        if w is None:
            continue
        for c in w.findall('combine')[:1]:
            for t in W.get_word(c, w.get('l'))[:1]:
                if t in W.by_id and not _is_root(W.by_id[t]) and nodes[i]['k'] != 'root':
                    edge(i, t, 'combine')
    # filed under a root: the roots of Eldamo's list (roots-np: speech="root", no <combine>) nested in its page,
    # at any depth, as Eldamo's root pages nest them -- not the page right above (ᴱ√TELE under √TELU, not ᴹ√TEL(U)),
    # and not a root merged by <combine>, which is linked as merged
    def in_list(x):
        return x.get('l') in PRIMITIVE and x.find('combine') is None and x.get('speech') == 'root'
    def reaches_list(w) -> bool:
        """A root whose <combine> leads to a root of the list (that root holds what is filed in it)."""
        seen = set()
        while w is not None and id(w) not in seen:
            seen.add(id(w))
            if in_list(w):
                return True
            nxt = [t for c in w.findall('combine')[:1] for t in W.get_word(c, w.get('l'))[:1]]
            w = W.by_id.get(nxt[0]) if nxt else None
        return False
    for rid in roots:
        w = W.by_id.get(rid)
        # a root of the list, or one merged into no root of it (ᴹ√AKLA(R), merged into the word ✶aklar(a))
        if w is None or not (in_list(w) or not reaches_list(w)):
            continue
        for x in w.iter('word'):
            if x is not w and in_list(x):
                edge(x.get('page-id'), rid, 'filed')
    for rid, r in roots.items():
        for x in r.get('from', ()):
            edge(x, rid, 'rootderiv')
    for key, rec in edges.items():
        if shortcut.get(key):
            rec['sc'] = 1
        if struck.get(key):
            rec['st'] = 1
    return nodes, edges, in_tree, entries


ORIGIN = {'deriv', 'element', 'combine', 'see', 'deprecated', 'cognate'}


def _list_rule(e: dict) -> str | None:
    """How the word's roots were found, by the first step of the way to them: through its elements
    ('elements' when two parts or more have roots, else 'element'), its derivation ('deriv', or
    'intermediate' through a form between), the word it is merged into ('combine'), the word its <see>
    names ('see'), the word it replaced ('deprecated'), a cognate ('cognate'), a struck reference ('struck')."""
    rs = e.get('roots') or []
    if not rs:
        return None
    path = rs[0].get('path') or []
    first = path[0][0] if path else 'd'
    named = {'s': 'see', 'c': 'combine', 'x': 'deprecated', 'k': 'cognate', 't': 'struck'}
    if first in named:
        return named[first]
    if first == 'e':
        return 'elements' if len({r.get('part', 0) for r in rs}) > 1 else 'element'
    if len(path) > 1:
        return 'intermediate'
    if any('part' in r for r in rs):
        return 'elements' if len({r.get('part', 0) for r in rs}) > 1 else 'element'
    return 'deriv'


def _by_lists(W, nodes: dict, entries: dict, in_tree: set) -> None:
    """The marks of the page, by Eldamo's lists (shared/graph_lists.py): the group of a word (grp), what
    kind of record it is (x: d deprecated, m a form merged into a word, o another word outside the lists,
    n a name), its kind on the graph (k), Eldamo's ⚠️ (wn), the Neo-Quenya spelling (sp); for the roots of
    roots-np and those words use outside it: recommended or not (rec, wn), outside the list (nl), the
    language in brackets (al), what to use instead (ins), how many words of the lists come from it (dc)."""
    from .graph_lists import GROUPS, WORD_EARLY, Lists, normalize_spelling
    L = Lists(W)
    for n in nodes.values():
        if n['k'] != 'root':
            for k in ('grp', 'x', 's', 'wn', 'sp', 'r'):
                n.pop(k, None)
            if not n.get('cg'):
                n['k'] = 'protoform' if n['l'] in PRIMITIVE else 'form'
            n['_new'] = 1
        else:
            for k in ('rec', 'wn', 'al', 'nl', 'ins', 'dc'):
                n.pop(k, None)
    for i, n in nodes.items():
        w = L.by_id.get(i)
        if w is not None:
            g = w.get('gloss') if n['k'] == 'root' else (w.get('gloss') or w.get('ngloss'))
            if g:
                n['g'] = g
            else:
                n.pop('g', None)
    listed_words = []
    for pid, group, kind in L.kinds():
        n = nodes.get(pid)
        if n is None:
            continue
        w = L.by_id[pid]
        if kind == 'other':
            want = 'protoform' if L.lang(w) in PRIMITIVE else 'form'
            if n.pop('_new', None):
                n['k'] = want
            elif n['k'] != 'word' and KINDS.index(want) > KINDS.index(n['k']):
                n['k'] = want
        else:
            n.pop('_new', None)
            n['k'] = 'word'
        n['grp'] = group
        if kind == 'deprecated':
            n['x'] = 'd'
        elif kind == 'merged':
            n['x'] = 'm'
        elif kind == 'other':
            n['x'] = 'o'
        elif kind == 'name':
            n['x'] = 'n'
        n['s'] = L.speech(w) or ''
        if pid in entries:
            r = _list_rule(entries[pid])
            if r:
                n['r'] = r
            # a root reached through a link that is not a derivation of the same word (a replaced word, a
            # cognate, a struck reference) anywhere on the way
            if any(step in ('x', 'k', 't') for x in entries[pid].get('roots') or () for step, _ in x.get('path') or ()):
                n['u'] = 1
        if group == 'nq' and kind != 'merged' and normalize_spelling(w.get('v')) != w.get('v'):
            n['sp'] = normalize_spelling(w.get('v'))
        warn, _ = L.warnings(w, early=WORD_EARLY)
        if warn:
            n['wn'] = [WARN.index(x) for x in warn]
        if kind == 'listed':
            listed_words.append(pid)
    for n in nodes.values():
        n.pop('_new', None)
        n.pop('iv', None)
    for i in in_tree:
        if i in nodes and nodes[i].get('x') in ('o', 'n'):
            nodes[i]['iv'] = 1
    # the index of roots: roots-np, and the roots the words of the lists use that reach no root of it
    users = {}
    for pid in listed_words:
        seen = set()
        for r in (entries.get(pid) or {}).get('roots') or []:
            rid = r['id']
            for t in [rid] + [x for x in L.merged_chain(rid) if x in L.by_id and L.is_root(L.by_id[x])]:
                if (t, pid) not in seen:
                    seen.add((t, pid))
                    users[t] = users.get(t, 0) + 1
    index = [w.get('page-id') for w in L.words if L.in_list(w)]
    listed = set(index)
    extra = [pid for pid in users if pid not in listed and not any(t in listed for t in L.merged_chain(pid))]
    for pid in index + extra:
        n = nodes.get(pid)
        if n is None:
            continue
        w = L.by_id[pid]
        n['k'] = 'root'
        warn, dep = L.warnings(w)
        n['rec'] = 0 if warn else 1
        if warn:
            n['wn'] = [WARN.index(x) for x in warn]
        al = L.root_alt_lang(w)
        if al:
            n['al'] = al
        if pid not in listed:
            n['nl'] = 1
        ins = [t.get('page-id') for x in dep for t in L.get_word(x, w)[:1]]
        if ins:
            n['ins'] = ins
        if users.get(pid):
            n['dc'] = users[pid]


def build(branches: dict) -> dict:
    """The graph of origins from Quettamin's lexicon and index of roots (_own), finished for the page:
    the nodes that start no chain (nr, ds), Eldamo's neo glosses (ng), the pages of the atlas (qm)."""
    from .lexicon import words
    W = words()
    nodes, edges, in_tree, entries = _own(branches)
    _by_lists(W, nodes, entries, in_tree)
    # a root named directly beside a derivation that reaches the same root through a form between (Q.
    # -(n)dur < √(N)DUR in PE17/152, and < ✶-ndūr < √(N)DUR): the direct link is a shortcut of the longer way
    up = {}
    for (a, b, rel) in edges:
        if rel in ('deriv', 'combine'):
            up.setdefault(b, set()).add(a)
    def reaches(x, target, seen):
        for y in up.get(x, ()):
            if y == target or (y not in seen and not seen.add(y) and reaches(y, target, seen)):
                return True
        return False
    for (a, b, rel), rec in edges.items():
        if rel != 'deriv' or nodes[a]['k'] != 'root':
            continue
        others = [p for p in up.get(b, ()) if p != a and (p, b, 'deriv') in edges]
        if any(reaches(p, a, {p}) for p in others):
            rec['sc'] = 1
        else:
            rec.pop('sc', None)
    # the forms the parent's references write (the card's "written"), for every derivation and element
    from .graph_lists import written
    for (a, b, rel), rec in edges.items():
        if rel in ('deriv', 'element'):
            rec.pop('w', None)
            wr = written(W, b, a, rel)
            if wr:
                rec['w'] = wr
    origin = ORIGIN
    down = {}
    for (a, b, rel), e in edges.items():
        if rel in origin and not e.get('nm'):
            down.setdefault(a, []).append(b)
    reached = {i for i, n in nodes.items() if n['k'] == 'root'}
    todo = list(reached)
    while todo:
        for y in down.get(todo.pop(), ()):
            if y not in reached:
                reached.add(y)
                todo.append(y)
    for i, n in nodes.items():
        # a word with an entry goes back to a root exactly when its entry has roots (a cognate counts for
        # the word itself only)
        if n['k'] == 'root' or (bool(entries[i].get('roots')) if i in entries else i in reached):
            continue
        n['nr'] = 1
        seen, todo = {i}, [i]
        while todo:
            for y in down.get(todo.pop(), ()):
                if y not in seen:
                    seen.add(y)
                    todo.append(y)
        ds = sum(1 for y in seen if y != i and nodes[y].get('grp') and not nodes[y].get('x'))
        if ds:
            n['ds'] = ds
    # Eldamo's neo gloss (@ngloss: the gloss with the senses of the forms filed under the word, each with its
    # marker, and ⚠️ before senses to avoid), shown instead of the gloss in the Neo-Eldarin vocabulary
    for i, n in nodes.items():
        w = W.by_id.get(i)
        ng = w.get('ngloss') if w is not None else None
        if ng and ng != (w.get('gloss') or n.get('g')):
            n['ng'] = ng
    known = {e['id'] for d in branches.values() for e in d['lexicon']}
    known |= set(root_index.build({b: d['lexicon'] for b, d in branches.items()}))
    for i in known & set(nodes):
        nodes[i]['qm'] = 1
    ids = list(nodes)
    index = {x: k for k, x in enumerate(ids)}
    return {
        'version': meta()['eldamo_version'],
        'rels': RELS, 'kinds': KINDS, 'warn': WARN,
        # the unexpected etymologies picked by hand (the list itself, app/graph_unexpected.json; once a copy of
        # quettamar's data/unexpected.json, which is no longer kept up)
        'unexpected': json.loads((APP / 'graph_unexpected.json').read_text(encoding='utf-8')),
        'ids': ids,
        'nodes': [nodes[x] for x in ids],
        'edges': [[index[a], index[b], RELS.index(rel)] + ([e] if e else []) for (a, b, rel), e in edges.items()],
    }


# Quettamin's changes to the page of neo-roots, applied at build time, so that a new version of
# graph_template.html and graph_messages.json is taken over by copying the two files
HEAD = """<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title data-i18n="page.title">Quettamin — граф происхождения</title>
<style>html{color-scheme:light}body{margin:0;font:14px system-ui,sans-serif}[hidden]{display:none!important}</style>
"""
ADAPT = [
    # the page offline: no web fonts (the system ones in the stacks of the page), d3 embedded
    ('<title>Neo-Roots Graph</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
     '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
     '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n', HEAD),
    ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400&family=IBM+Plex+Sans:'
     'wght@400;500;600&family=Noto+Serif:ital,wght@0,500;0,600;1,400;1,500&display=swap">\n', ''),
    ('<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.8.5/d3.min.js"></script>', '<script>\n/*D3*/\n</script>'),
    # from the card of a node back to Quettamin
    ("      ${/^\\d+$/.test(id) ? `<a class=\"ext\" href=\"${SITE}${esc(id)}.html${tolkien() ? '' : '?neo'}\"",
     "      ${n.qm ? `<a class=\"ext\" href=\"index.html#${n.k === 'root' ? 'r' : 'w'}=${esc(id)}\">${esc(t('card.quettamin'))}</a>` : ''}\n"
     "      ${/^\\d+$/.test(id) ? `<a class=\"ext\" href=\"${SITE}${esc(id)}.html${tolkien() ? '' : '?neo'}\""),
    # the language and the theme chosen here and in the atlas are one choice
    ("const LANG_KEY = 'neo-roots-lang';", "const LANG_KEY = 'quettamin-lang';"),
    ("const THEME_KEY = 'neo-roots-theme';", "const THEME_KEY = 'quettamin-theme';"),
    ("localStorage.getItem('neo-roots-order')", "localStorage.getItem('quettamin-graph-order')"),
    ("localStorage.getItem('neo-roots-vocab')", "localStorage.getItem('quettamin-graph-vocab')"),
    ("const UX_KEY = 'neo-roots-ux';", "const UX_KEY = 'quettamin-graph-ux';"),
    ("localStorage.setItem('neo-roots-vocab', vocab)", "localStorage.setItem('quettamin-graph-vocab', vocab)"),
    ("localStorage.setItem('neo-roots-order', colOrder)", "localStorage.setItem('quettamin-graph-order', colOrder)"),
    # exported files named after Quettamin
    ("return 'neo-roots-' + (f || 'graph');", "return 'quettamin-' + (f || 'graph');"),
    ("saveFile('neo-roots-origins-map.png'", "saveFile('quettamin-origins-map.png'"),
]
# the page groups the words by Eldamo's lists and counts by them, as neo-roots does, so its own texts
# stand; Quettamin names the page and links back to itself
MESSAGES = {
    'page.title': ('Quettamin — граф происхождения', 'Quettamin — the graph of origins'),
    'page.h1': ('Quettamin: граф происхождения', 'Quettamin: the graph of origins'),
    'card.quettamin': ('открыть в Quettamin', 'open in Quettamin'),
}


def page_html(graph: dict) -> str:
    page = (APP / 'graph_template.html').read_text(encoding='utf-8')
    for a, b in ADAPT:
        if page.count(a) != 1:
            raise SystemExit(f'app/graph_template.html: the place of a Quettamin change is not found once: {a[:60]!r}')
        page = page.replace(a, b)
    if '</head>' not in page:
        # the template is a page body: the head ends before its first element
        k = page.index('<div class="app">')
        page = page[:k] + '</head>\n<body>\n' + page[k:] + '\n</body>\n</html>\n'
    for marker in ('/*GRAPH*/', '/*MESSAGES*/', '/*D3*/'):
        if page.count(marker) != 1:
            raise SystemExit(f'app/graph_template.html must contain {marker} exactly once')
    catalog = json.loads((APP / 'graph_messages.json').read_text(encoding='utf-8'))
    for k, (ru, en) in MESSAGES.items():
        catalog[k] = {'ru': ru, 'en': en}
    d3 = (APP / 'vendor' / 'd3.min.js').read_text(encoding='utf-8').strip().replace('</script', '<\\/script')
    page = page.replace('/*MESSAGES*/', embed_json(catalog), 1)
    page = page.replace('/*D3*/', d3, 1)
    return page.replace('/*GRAPH*/', embed_json(graph), 1)


def write_graph(branches: dict) -> None:
    write_text(APP / 'graph.html', page_html(build(branches)))
