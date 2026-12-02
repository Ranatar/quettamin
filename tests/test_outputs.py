"""Files on disk are the current build of the bundled source and read back intact."""
import json
import re
import unittest
import xml.etree.ElementTree as ET

from tests.support import ROOT, branches
from shared.app import payload
from shared.exports import canonical
from shared.io import dumps
from shared.pipeline import DATA_FILES


class Outputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = branches()

    def test_branch_files_are_current(self):
        for b, d in self.data.items():
            for name in DATA_FILES:
                path = ROOT / 'branches' / b / 'data' / f'{name}.json'
                with self.subTest(file=str(path.relative_to(ROOT))):
                    self.assertEqual(path.read_text(encoding='utf-8'), dumps(d[name]),
                                     'stale: run python scripts/build.py')

    def test_canonical_export(self):
        path = ROOT / 'exports' / 'canonical.json'
        self.assertEqual(json.loads(path.read_text(encoding='utf-8')), json.loads(dumps(canonical(self.data))))

    def test_graphml(self):
        tree = ET.parse(ROOT / 'exports' / 'atlas.graphml')
        ns = {'g': 'http://graphml.graphdrawing.org/xmlns'}
        edges = tree.getroot().findall('.//g:edge', ns)
        self.assertEqual(len(edges), sum(len(d['edges']) for d in self.data.values()))

    def _embedded(self, path, element_id):
        html = path.read_text(encoding='utf-8')
        m = re.search(r'<script type="application/json" id="%s">(.*?)</script>' % element_id, html, re.S)
        self.assertIsNotNone(m)
        self.assertNotRegex(html, r'@@[A-Z_]+@@')        # every template marker is filled
        return json.loads(m.group(1))

    def test_atlas_embeds_current_payload(self):
        got = self._embedded(ROOT / 'app' / 'index.html', 'atlas-data')
        self.assertEqual(got, json.loads(dumps(payload(self.data))))

    def test_corpus_browser(self):
        got = self._embedded(ROOT / 'app' / 'corpus.html', 'corpus-data')
        for b, d in self.data.items():
            self.assertEqual(len(got['branches'][b]['derivations']), len(d['derivations']))

    def test_text_outputs_are_utf8_lf(self):
        for path in [*ROOT.glob('branches/*/data/*.json'), *ROOT.glob('branches/*/catalog.md'),
                     ROOT / 'reports' / 'audit.md', ROOT / 'reports' / 'audit.json', ROOT / 'app' / 'index.html',
                     ROOT / 'app' / 'corpus.html', ROOT / 'app' / 'graph.html', ROOT / 'exports' / 'canonical.json', ROOT / 'exports' / 'atlas.graphml']:
            raw = path.read_bytes()
            raw.decode('utf-8')
            self.assertNotIn(b'\r\n', raw, path)


class InterfaceCatalog(unittest.TestCase):
    """app/messages.json: every key the interface uses exists, in both languages, with the same placeholders."""
    DYNAMIC = {'tag.': ['suffix', 'prefix'], 'problem.': ['initial', 'cluster', 'final'], 'branch.': ['quenya', 'sindarin'],
               'route.': ['attested', 'same', 'forward', 'backDirect', 'backPrimitive', 'backRoot', 'cognateLink', 'viaPrimitive',
                          'nearSame', 'nearClose', 'link', 'unchanged', 'reetymology', 'then', 'byElements', 'partialLink', 'irregularLaw', 'composed', 'composedUnconfirmed',
                          'primitiveEldamo', 'primitiveCognate', 'agreedCognate', 'byCognate', 'sharedPrimitive', 'sameForm'],
               'card.root.': ['element', 'cognate', 'source', 'combine', 'see', 'deprecated', 'struck'],
               'root.via.': ['element', 'cognate', 'source', 'combine', 'see', 'deprecated', 'instead', 'borrowed', 'struck'],
               'root.warn.': [w + t for w in ('deprecated', 'deleted', 'rejected', 'doubtful', 'unglossed', 'early') for t in ('', '.title')],
               'rootCard.lang.': ['p', 'mp', 'ep', 'np'],
               'tree.rel.': ['e', 'd', 'c', 's', 'x', 'k', 't'],
               'ipa.': ['labial', 'dental', 'palatal', 'velar', 'labiovelar', 'glottal', 'stop', 'fricative', 'nasal',
                        'lateral', 'trill', 'approximant', 'high', 'mid', 'low', 'front', 'central', 'back']}
    FILES = ('runtime.js', 'word_ui.js', 'wordform_ui.js', 'reconstruct_ui.js', 'roots_ui.js', 'intro.js', 'corpus_template.html')

    @classmethod
    def setUpClass(cls):
        cls.messages = json.loads((ROOT / 'app' / 'messages.json').read_text(encoding='utf-8'))

    def used(self):
        keys = {p + k for p, ks in self.DYNAMIC.items() for k in ks}
        call = re.compile(r"\b(?:T|TN|I18N\.tn?)\(([^()]*(?:\([^()]*\)[^()]*)*)\)")
        for name in self.FILES:
            text = (ROOT / 'app' / name).read_text(encoding='utf-8')
            for args in call.findall(text):
                keys.update(k for k in re.findall(r"'([a-zA-Z]+\.[A-Za-z_.-]*)'", args) if not k.endswith('.'))
            # tables of labels read in the current language (I18N.labels)
            for args in re.findall(r"labels\(\{(.*?)\}\)", text, re.S):
                keys.update(re.findall(r"'([a-zA-Z]+\.[A-Za-z_.-]*)'", args))
        for name in ('template.html', 'corpus_template.html'):
            text = (ROOT / 'app' / name).read_text(encoding='utf-8')
            keys.update(re.findall(r'data-i18n(?:-html)?="([^"]+)"', text))
            for attrs in re.findall(r'data-i18n-attr="([^"]+)"', text):
                keys.update(pair.split(':')[1].strip() for pair in attrs.split(';'))
        return keys

    def test_no_untranslated_text_in_sources(self):
        """Russian interface text lives only in the catalog: none in the code outside comments,
        and in the templates only as the default text of an element marked for translation."""
        from html.parser import HTMLParser
        cyr = re.compile('[А-Яа-яЁё]')
        for name in ('router.js', 'wordform.js', 'word_ui.js', 'wordform_ui.js', 'reconstruct_ui.js', 'roots_ui.js', 'intro.js',
                     'runtime.js', 'i18n.js'):
            text = (ROOT / 'app' / name).read_text(encoding='utf-8')
            code = re.sub(r'/\*.*?\*/', '', text, flags=re.S)
            for k, line in enumerate(code.split('\n'), 1):
                line = re.sub(r'(^|\s)//.*$', '', line)
                self.assertNotRegex(line, cyr, f'{name}: {line.strip()[:80]}')

        class Check(HTMLParser):
            VOID = {'meta', 'link', 'input', 'br', 'img', 'hr', 'source', 'col', 'wbr'}

            def __init__(self):
                super().__init__()
                self.stack, self.bad, self.script = [], [], False

            def handle_starttag(self, tag, attrs):
                a = dict(attrs)
                covered = {pair.split(':')[0].strip() for pair in (a.get('data-i18n-attr') or '').split(';') if pair}
                for k, v in attrs:
                    if v and cyr.search(v) and k not in covered and not k.startswith('data-'):
                        self.bad.append(f'<{tag} {k}="{v[:40]}">')
                self.script = tag in ('script', 'style')
                if tag not in self.VOID:
                    self.stack.append('data-i18n' in a or 'data-i18n-html' in a)

            def handle_endtag(self, tag):
                self.script = False
                if tag not in self.VOID and self.stack:
                    self.stack.pop()

            def handle_data(self, data):
                if not self.script and cyr.search(data) and not any(self.stack):
                    self.bad.append(data.strip()[:60])

        for name in ('template.html', 'corpus_template.html'):
            html = (ROOT / 'app' / name).read_text(encoding='utf-8')
            html = re.sub(r'<script\b[^>]*>.*?</script>', '', html, flags=re.S)   # the code is checked above
            c = Check()
            c.feed(html)
            self.assertEqual(c.bad, [], name)

    def test_keys(self):
        used = self.used()
        self.assertEqual(sorted(used - set(self.messages)), [], 'keys missing from app/messages.json')
        self.assertEqual(sorted(set(self.messages) - used), [], 'unused keys in app/messages.json')

    def test_languages_and_placeholders(self):
        def texts(v):
            return list(v.values()) if isinstance(v, dict) else [v]
        for key, entry in self.messages.items():
            self.assertEqual(set(entry), {'ru', 'en'}, key)
            ru, en = entry['ru'], entry['en']
            if isinstance(ru, dict):
                self.assertEqual(set(ru), {'one', 'few', 'many'}, key)
                self.assertEqual(set(en), {'one', 'other'}, key)
            self.assertFalse(any(re.search('[А-Яа-яЁё]', t) for t in texts(en)) and key not in ('lang.switch', 'lang.title'), key)
            names = {frozenset(re.findall(r'\{(\w+)\}', t)) for t in texts(ru) + texts(en)}
            self.assertEqual(len(names), 1, key)


if __name__ == '__main__':
    unittest.main()


class GraphPage(unittest.TestCase):
    def test_elements_beside_derivation(self):
        # Q. calima < √KAL: its elements cal- and -ima are drawn too (neo-roots: element_parts)
        from shared.graph_page import build
        g = build(branches())
        at = {x: k for k, x in enumerate(g['ids'])}
        el = g['rels'].index('element')
        into = {(e[0], e[1]) for e in g['edges'] if e[2] == el}
        calima = next(i for i, n in zip(g['ids'], g['nodes']) if n['f'] == 'calima' and n['l'] == 'q')
        for part in ('2707296195', '2305656567'):        # cal-, -ima
            self.assertIn((at[part], at[calima]), into)

    def test_struck_references(self):
        # ᴱQ. er¹ derives from ᴱ√ERE only by a reference Tolkien struck out: its roots come by it (the
        # lowest rank, neo-roots' rule 9) and the graph draws that link as struck
        from shared.graph_page import build
        data = branches()
        e = next(x for x in data['quenya']['lexicon'] if x['lang'] == 'eq' and x['form'] == 'er¹')
        self.assertEqual([(r['form'], r.get('via')) for r in e['roots']], [('ERE', 'struck')])
        g = build(data)
        at = {x: k for k, x in enumerate(g['ids'])}
        self.assertTrue(any(ed[1] == at[e['id']] and len(ed) > 3 and ed[3].get('st') for ed in g['edges']))

    def test_paths_of_another_shape_and_struck_beside(self):
        # Q. Elda < ✶elenā = √EL + -ā, and < ✶edelā < √DEL², < ✶edelō < √DEL¹: alternatives of one part;
        # ᴹQ. Elda < ᴹ√ELED, and by references Tolkien struck out ᴹ√LED, ᴹ√EDE(L): shown beside, not used
        data = branches()
        q = next(x for x in data['quenya']['lexicon'] if x['lang'] == 'q' and x['form'] == 'Elda')
        self.assertTrue({'EL', 'DEL¹', 'DEL²'} <= {r['form'] for r in q['roots']})
        mq = next(x for x in data['quenya']['lexicon'] if x['lang'] == 'mq' and x['form'] == 'Elda')
        self.assertEqual([r['form'] for r in mq['roots']], ['ELED'])
        self.assertIn('LED', [r['form'] for r in mq.get('also', [])])

    def test_ref_analysing_another_form(self):
        # ᴹ✶parkā: the ref ᴹ✶apparkā = ᴹ√A + parkā analyses its intensive form; ᴹ√A is not its root.
        # G. Tol Erethrin: the elements of the fullest analysis (tol + erethrin, not tol alone)
        data = branches()
        parka = next(x for x in data['quenya']['lexicon'] if x['lang'] == 'mp' and x['form'] == 'parkā')
        self.assertNotIn('A', [r['form'] for r in parka.get('roots', [])])
        tol = next(x for x in data['sindarin']['lexicon'] if x['lang'] == 'g' and x['form'] == 'Tol Erethrin')
        self.assertGreaterEqual(len(tol.get('elements') or []), 2)

    def test_inflected_ref_and_one_element(self):
        # ᴹQ. tára: antara [intensive] = an- analyses the intensive form, so tára keeps √TĀ of its derivation.
        # S. edraith = et + ✶rekti: √REK is the other part; Q. Utumno: √TUP of ✶utupnū is a variant of tumbo's √TUB
        data = branches()
        def roots(br, lang, form):
            e = next(x for x in data[br]['lexicon'] if x['lang'] == lang and x['form'] == form)
            return {(r['form'], r.get('part', 0)) for r in e.get('roots', [])}
        self.assertEqual({f for f, _ in roots('quenya', 'mq', 'tára')}, {'TĀ/TAƷ'})
        self.assertEqual({p for f, p in roots('sindarin', 's', 'edraith') if f == 'REK'}, {1})
        self.assertEqual({p for _, p in roots('quenya', 'q', 'Utumno')}, {0})
        self.assertIn('TUP', {f for f, _ in roots('quenya', 'q', 'Utumno')})

    def test_graph_is_quettamar(self):
        # the graph of origins is quettamar's graph (vendor/quettamar, run on the same XML) as it is: Quettamin
        # adds only qm, the pages its atlas has, to which the card links
        from shared.graph_page import build, neo_roots
        a, _ = neo_roots()
        data = branches()
        g = build(data)
        self.assertEqual({k: v for k, v in g.items() if k != 'nodes'}, {k: v for k, v in a.items() if k != 'nodes'})
        self.assertEqual([{k: v for k, v in n.items() if k != 'qm'} for n in g['nodes']], a['nodes'])
        nodes = dict(zip(g['ids'], g['nodes']))
        lexicon = {e['id'] for d in data.values() for e in d['lexicon']}
        self.assertTrue(all(nodes[i].get('qm') for i in lexicon))
        by = {(n['l'], n['f']): i for i, n in nodes.items()}
        self.assertFalse(nodes[by[('un', 'Umbar')]].get('qm'))

    def test_lexicon_inside_graph(self):
        # Quettamin's own graph from its lexicon (_own) is a cross-check of quettamar's: every page of it is a
        # node, every link of origin it draws links the same pair. The one exception: S. Turgon < ✶Turukondō,
        # which Quettamin takes for a struck reference's only (its _struck_from does not leave out the
        # derivations live references give too); quettamar has it among the roots also given (also)
        from shared.graph_page import ORIGIN, _own, build
        data = branches()
        g = build(data)
        nodes, edges, _, _ = _own(data)
        self.assertEqual([i for i in nodes if i not in set(g['ids'])], [])
        pairs = {(g['ids'][e[0]], g['ids'][e[1]]) for e in g['edges']}
        pairs |= {(b, a) for a, b in pairs}
        loose = sorted((a, b, r) for a, b, r in edges if r in ORIGIN | {'rootderiv'} and (a, b) not in pairs)
        self.assertEqual(loose, [('2302492525', '3977111127', 'deriv')])

    def test_graph_links(self):
        # non-Elvish words on the trees (Ad. Umbar in Q. Umbardacil), derivations only struck references give
        # beside the other paths (ᴹ√NEY -> ᴹQ. níte), a rootless element down to its primitive form (Q. -ima <
        # ✶-imā in calima), a root from a root merged into a word (ᴹ√MIN -> ᴹ√MINIK(W)); a root merged by
        # <combine> is not filed under the same root again
        from shared.graph_page import build
        g = build(branches())
        nodes = dict(zip(g['ids'], g['nodes']))
        links = {(g['ids'][e[0]], g['ids'][e[1]], g['rels'][e[2]]): e[3] if len(e) > 3 else {} for e in g['edges']}
        by = {(n['l'], n['f']): i for i, n in nodes.items()}
        self.assertIn((by[('un', 'Umbar')], by[('q', 'Umbardacil')], 'element'), links)
        self.assertTrue(links[(by[('mp', 'NEY')], by[('mq', 'níte')], 'deriv')].get('st'))
        self.assertIn((by[('p', '-imā')], by[('q', '-ima')], 'deriv'), links)
        self.assertIn((by[('mp', 'MIN')], by[('mp', 'MINIK(W)')], 'rootderiv'), links)
        self.assertFalse([k for k in links if k[2] == 'filed' and (k[0], k[1], 'merged') in links])

    def test_unexpected_etymologies_on_graph(self):
        # the hand-picked list (quettamar data/unexpected.json) is on Quettamin's graph whole: every page of every
        # entry is a node (the roots Tolkien rejected, ᴹ√DAƷ, √GALAB, are roots of the graph)
        from shared.graph_page import build
        graph = build(branches())
        ids = set(graph['ids'])
        entries = graph['unexpected']['entries']
        lost = [e['en'] for e in entries if not any(x in ids for x in e['ids'])]
        self.assertEqual(lost, [])
        missing = sorted({x for e in entries for x in e['ids'] if x not in ids})
        self.assertEqual(missing, [])

    def test_outside_words_and_cognates(self):
        # words outside the research are on the graph only, under the switch of other ⚠️ words: S. ron, which
        # Tolkien rejected (and Eldamo deprecates), and Early Noldorin ᴱN. lamthanc; the lexicon has neither.
        # Cognates are Eldamo's section as neo-roots computes it: ᴱQ. Mar gets ᴱ√MARA² through one
        from shared.graph_page import build
        data = branches()
        graph = build(data)
        nodes = dict(zip(graph['ids'], graph['nodes']))
        ron = nodes['1000921727']
        self.assertEqual(ron['x'], 'd')
        self.assertIn(graph['warn'].index('rejected'), ron['wn'])
        self.assertEqual(nodes['4219651295']['l'], 'en')
        lexicon_ids = {e['id'] for b in data for e in data[b]['lexicon']}
        self.assertNotIn('1000921727', lexicon_ids)
        self.assertNotIn('4219651295', lexicon_ids)
        self.assertTrue(any(e['id'] == '1000921727' for e in data['sindarin']['outside']))
        mar = next(e for e in data['quenya']['lexicon'] if e['lang'] == 'eq' and e['form'] == 'Mar')
        self.assertIn('MARA²', {r['form'] for r in mar.get('roots', [])})

    def test_base_of_neo_word(self):
        # ᴺQ.[ᴱQ.] yaxë is made from ᴱQ. yaksi, not from ᴱQ. mui, which it replaced
        yaxe = next(x for x in branches()['quenya']['lexicon'] if x['lang'] == 'nq' and x['form'] == 'yaxë')
        self.assertEqual(yaxe['alt_source']['form'], 'yaksi')
