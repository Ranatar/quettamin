"""app/graph.html: the graph of origins -- words, primitive forms and roots of both branches,
linked from the origin to what comes from it.

The page is quettamar's graph of neo-roots, page and data alike: graph_template.html and
graph_messages.json (app/), and the graph neo_roots.py and make_graph.py make (vendor/quettamar),
all copied unchanged. Nodes are Eldamo pages, keyed by page id; edges go from the origin to what
comes from it (root -> primitive form -> word) with the relation: deriv, element, combine, see,
deprecated, cognate (the trees of the words) and merged, filed, rootderiv (the index of roots).
Quettamin's own graph from its lexicon (_own) stays as a cross-check: everything in it is in
quettamar's. d3 is embedded (app/vendor/d3.min.js, ISC licence), so the page works without a
network, as the rest of Quettamin does.
"""
from __future__ import annotations

import json
from functools import lru_cache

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
    """Quettamin's own graph, a cross-check of quettamar's (tests: test_lexicon_inside_graph): every word
    of both branches from its lexicon, with the paths to the roots it finds (nodes, edges, the nodes on
    some word's way to a root, the lexicon entries). Until 3.32 the page was made from it; since 3.33
    the page is quettamar's graph, which holds all of it."""
    from .lexicon import words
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

    def edge(a, b, rel, written=None, sc=False, st=False):
        if a not in nodes or b not in nodes or a == b:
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
    for wid, e in entries.items():
        for x in e.get('elements') or ():
            i = x.get('id')
            if i and (i, wid, 'deriv') not in edges:
                edge(i, wid, 'element')
    for wid, e in entries.items():
        links = e.get('links') or {}
        for t in links.get('combine', ())[:1]:
            if t.get('id') in entries:
                edge(wid, t['id'], 'combine')
        ins = [t['id'] for t in links.get('deprecated', ()) if t.get('id') in nodes]
        for t in ins:
            edge(wid, t, 'instead')
        if ins and wid in nodes:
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
    for rid, r in roots.items():
        for x in r.get('merged', ()):
            edge(x, rid, 'merged')
        for x in r.get('here', ()):
            edge(x, rid, 'filed')
        for x in r.get('from', ()):
            edge(x, rid, 'rootderiv')
    for key, rec in edges.items():
        if shortcut.get(key):
            rec['sc'] = 1
        if struck.get(key):
            rec['st'] = 1
    return nodes, edges, in_tree, entries


VENDOR = ROOT / 'vendor' / 'quettamar'
ORIGIN = {'deriv', 'element', 'combine', 'see', 'deprecated', 'cognate'}


def _vendored(name: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f'quettamar_{name}', VENDOR / f'{name}.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@lru_cache(maxsize=1)
def neo_roots() -> tuple:
    """quettamar's graph, made by its own code (vendor/quettamar: neo_roots.py and make_graph.py,
    copied unchanged) from the same eldamo-data.xml and the same list of unexpected etymologies:
    (graph, neo-roots.json). The two scripts work with files, so they run in a temporary folder laid
    out as the repository is (data/eldamo-data.xml, data/unexpected.json, graph_messages.json); make_graph.py
    is given a bare template."""
    import contextlib
    import io
    import tempfile
    from pathlib import Path
    from .source import xml_bytes
    nr, mg = _vendored('neo_roots'), _vendored('make_graph')
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        tmp = Path(tmp)
        (tmp / 'data').mkdir()
        (tmp / 'data' / 'eldamo-data.xml').write_bytes(xml_bytes())
        (tmp / 'data' / 'unexpected.json').write_bytes((APP / 'graph_unexpected.json').read_bytes())
        if nr.main(['neo_roots.py', str(tmp / 'data' / 'eldamo-data.xml'), str(tmp / 'neo-roots.json')]):
            raise SystemExit('vendor/quettamar/neo_roots.py failed')
        (tmp / 'template.html').write_text('/*GRAPH*/\n/*MESSAGES*/', encoding='utf-8')
        (tmp / 'graph_messages.json').write_text('{}', encoding='utf-8')
        mg.main(str(tmp / 'neo-roots.json'), str(tmp / 'template.html'), str(tmp / 'graph.html'))
        graph = json.loads((tmp / 'graph.html').read_text(encoding='utf-8').split('\n')[0])
        doc = json.loads((tmp / 'neo-roots.json').read_text(encoding='utf-8'))
    return graph, doc


def build(branches: dict) -> dict:
    """The graph of origins: quettamar's graph as it is -- the same data, the same rules, the same page
    (the words of both branches and the links among them are all there: _own, its cross-check, says so).
    Quettamin only marks the pages its atlas has (qm: a word of the lexicon, a root of its index), to
    which the card links."""
    g, _ = neo_roots()
    known = {e['id'] for d in branches.values() for e in d['lexicon']}
    known |= set(root_index.build({b: d['lexicon'] for b, d in branches.items()}))
    nodes = []
    for i, n in zip(g['ids'], g['nodes']):
        n = dict(n)
        if i in known:
            n['qm'] = 1
        nodes.append(n)
    return dict(g, nodes=nodes)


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
# the graph is quettamar's (its groups are the lists of Eldamo's vocabulary pages, its counts those of
# the lists), so its own texts stand; Quettamin names the page and links back to itself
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
