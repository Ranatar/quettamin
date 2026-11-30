"""app/graph.html: the graph of origins -- words, primitive forms and roots of both branches,
linked from the origin to what comes from it.

The page is neo-roots' graph (graph_template.html, graph_messages.json: an interactive d3
page by the author of neo-roots), filled with Quettamin's data in the same form (make_graph.py):
nodes are Eldamo pages, keyed by page id; edges go from the origin to what comes from it
(root -> primitive form -> word) with the relation: deriv, element, combine, see, deprecated,
cognate (the paths from each word to its roots, shared/lexicon.py) and merged, filed,
rootderiv (the index of roots, shared/root_index.py). d3 is embedded (app/vendor/d3.min.js,
ISC licence), so the page works without a network, as the rest of Quettamin does.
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


def build(branches: dict) -> dict:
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
    # nodes that do not go back to a root along the links of origin; `ds`, how many words come
    # from such a node (make_graph.py)
    origin = {'deriv', 'element', 'combine', 'see', 'deprecated', 'cognate'}
    down = {}
    for (a, b, rel) in edges:
        if rel in origin:
            down.setdefault(a, []).append(b)
    reached = {i for i, n in nodes.items() if n['k'] == 'root'}
    todo = list(reached)
    while todo:
        for y in down.get(todo.pop(), ()):
            if y not in reached:
                reached.add(y)
                todo.append(y)
    for i, n in nodes.items():
        # a word with an entry goes back to a root exactly when its entry has roots (a cognate counts
        # for the word itself only); make_graph.py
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
    ids = list(nodes)
    index = {x: k for k, x in enumerate(ids)}
    return {
        'version': meta()['eldamo_version'],
        'rels': RELS, 'kinds': KINDS, 'warn': WARN,
        # the unexpected etymologies picked by hand (quettamar data/unexpected.json, copied pristine)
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
    # the groups are the branches of Quettamin, not the lists of neo-roots
    ('<option value="nq">ᴺQ.</option>', '<option value="nq" data-i18n="group.nq">квенья</option>'),
    ('<option value="ns">ᴺS.</option>', '<option value="ns" data-i18n="group.ns">синдарин</option>'),
    ('<option value="np">ᴺ✶</option>', '<option value="np" data-i18n="group.np">праэльфийский</option>'),
    # from the card of a node back to Quettamin
    ("      ${/^\\d+$/.test(id) ? `<a class=\"ext\" href=\"${SITE}${esc(id)}.html${tolkien() ? '' : '?neo'}\"",
     "      ${/^\\d+$/.test(id) && (n.k === 'root' || n.grp) ? `<a class=\"ext\" href=\"index.html#${n.k === 'root' ? 'r' : 'w'}=${esc(id)}\">${esc(t('card.quettamin'))}</a>` : ''}\n"
     "      ${/^\\d+$/.test(id) ? `<a class=\"ext\" href=\"${SITE}${esc(id)}.html${tolkien() ? '' : '?neo'}\""),
    # the language and the theme chosen here and in the atlas are one choice
    ("const LANG_KEY = 'neo-roots-lang';", "const LANG_KEY = 'quettamin-lang';"),
    ("const THEME_KEY = 'neo-roots-theme';", "const THEME_KEY = 'quettamin-theme';"),
    ("localStorage.getItem('neo-roots-order')", "localStorage.getItem('quettamin-graph-order')"),
    # Quettamin has no lists of Eldamo's vocabulary pages: no words outside them to switch on (names are)
    ('        <label><input type="checkbox" id="show-oth"> <span data-i18n="filter.other">',
     '        <label hidden><input type="checkbox" id="show-oth"> <span data-i18n="filter.other">'),
    ("    [t('legend.n.other'), d3.symbol(d3.symbolCircle, 120)(), css('--n-form'), css('--n-form'), '2 2', 0.55],\n", ''),
    ("localStorage.getItem('neo-roots-vocab')", "localStorage.getItem('quettamin-graph-vocab')"),
    ("const UX_KEY = 'neo-roots-ux';", "const UX_KEY = 'quettamin-graph-ux';"),
    ("localStorage.setItem('neo-roots-vocab', vocab)", "localStorage.setItem('quettamin-graph-vocab', vocab)"),
    ("localStorage.setItem('neo-roots-order', colOrder)", "localStorage.setItem('quettamin-graph-order', colOrder)"),
    # exported files named after Quettamin
    ("return 'neo-roots-' + (f || 'graph');", "return 'quettamin-' + (f || 'graph');"),
    ("saveFile('neo-roots-origins-map.png'", "saveFile('quettamin-origins-map.png'"),
]
MESSAGES = {
    'page.title': ('Quettamin — граф происхождения', 'Quettamin — the graph of origins'),
    'page.h1': ('Quettamin: граф происхождения', 'Quettamin: the graph of origins'),
    'page.stat': ('Eldamo {v} · слов: {words} (и заменённых: {dep}, имён: {nam}) · корней: {roots} · связей: {edges}',
                  'Eldamo {v} · words: {words} (and deprecated: {dep}, names: {nam}) · roots: {roots} · links: {edges}'),
    'group.nq': ('квенья', 'Quenya'),
    'group.ns': ('синдарин', 'Sindarin'),
    'group.np': ('праэльфийский', 'Primitive Elvish'),
    'legend.n.nq': ('слово ветви квенья', 'word of the Quenya branch'),
    'legend.n.ns': ('слово ветви синдарина', 'word of the Sindarin branch'),
    'legend.n.proto': ('праформа', 'primitive form'),
    'tag.notListed': ('вне перечня Eldamo', "not in Eldamo's list"),
    'tag.noRootDerivatives': ('производных слов: {n}', 'words derived from it: {n}'),
    'card.quettamin': ('открыть в Quettamin', 'open in Quettamin'),
    'ux.st.o': ('вне исследования (отвергнутые Толкином, ранненолдоринские)', 'outside the research (rejected by Tolkien, Early Noldorin)'),
    'filter.deprecated': ('заменённые слова (Eldamo советует вместо них другие)', 'deprecated words (Eldamo suggests others instead)'),
    'speech.place-name': ('топоним', 'place name'),
    'speech.masc-name': ('мужское имя', 'masculine name'),
    'speech.proper-name': ('имя собственное', 'proper name'),
    'speech.fem-name': ('женское имя', 'feminine name'),
    'speech.collective-name': ('название народа', 'collective name'),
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
