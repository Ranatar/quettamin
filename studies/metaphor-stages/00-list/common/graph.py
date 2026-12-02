"""Shared code of 00-list: the graph the batches were cut from, the list at each step, the words of a gloss, markers.

The batches were cut from the graph page of quettamar (the data of index.html, built from Eldamo 0.8.14 by its
neo_roots.py and make_graph.py) and checked against its list, data/unexpected.json. The graph stayed the same over
all the steps (its nodes, edges and ids are equal in every commit from a8c1e82 to ec3239d), so data/graph.json.xz
keeps it once; data/lists.json.xz keeps the list as it was after each of the 14 commits that changed it (every
entry once, each commit as the numbers of its entries). Nothing here needs quettamar itself."""
import json, re, os, lzma, unicodedata
from pathlib import Path

LIST = Path(__file__).resolve().parents[1]           # 00-list
DATA = LIST / 'data'
_graph = _lists = None


REPO = LIST.parents[2]                                # the Quettamin clone


def graph():
    """The graph of the batches (data/graph.json.xz); with GRAPH=current in the environment, Quettamin's own graph
    as it is now (the data of app/graph.html), for 10-check: the same cut on today's graph."""
    global _graph
    if _graph is None:
        if os.environ.get('GRAPH') == 'current':
            html = (REPO / 'app' / 'graph.html').read_text(encoding='utf-8')
            _graph = json.loads(re.search(r'id="graph-data">(.*?)</script>', html, re.S).group(1).replace('<\\/', '</'))
        else:
            with lzma.open(DATA / 'graph.json.xz', 'rt', encoding='utf-8') as f:
                _graph = json.load(f)
    return _graph


def lists():
    global _lists
    if _lists is None:
        with lzma.open(DATA / 'lists.json.xz', 'rt', encoding='utf-8') as f:
            _lists = json.load(f)
    return _lists


def steps():
    """The commits of the list in order: commit, date, subject, entries."""
    L = lists()
    return [{**c, 'entries': [L['entries'][k] for k in c['entries']]} for c in L['commits']]


def listed(commit):
    """The entries of the list after that commit."""
    for c in lists()['commits']:
        if c['commit'] == commit:
            return [lists()['entries'][k] for k in c['entries']]
    raise KeyError(commit)


# the words of a gloss: its English words of three letters and more, cut to five letters, without the bracketed
# remarks and the words of no content
STOP = set('the of to in on for with by from as at or and be lit orig thing one that which make cause made not a an is '
           'it its esp especially etc something someone person become being have has into out up down off over very '
           'also used use other kind small great'.split())


def words(g):
    return {w[:5] for w in re.findall('[a-z]+', re.sub(r'\[[^\]]*\]', '', (g or '').lower())) if len(w) > 2 and w not in STOP}


def soft(a, b):
    """The partial overlap of 06-partial: a word shared, yet at most a third of all the words, and two outside it."""
    A, B = words(a), words(b)
    inter = A & B
    if not inter or not A or not B:
        return False
    return len(inter) / len(A | B) <= 1 / 3 and len((A | B) - inter) >= 2


def fold(f):
    f = unicodedata.normalize('NFD', f.lower())
    return ''.join(c for c in f if not unicodedata.combining(c))


MK = {'eq': 'ᴱQ.', 'mq': 'ᴹQ.', 'q': 'Q.', 'nq': 'ᴺQ.', 'g': 'G.', 'en': 'ᴱN.', 'n': 'N.', 's': 'S.', 'ns': 'ᴺS.',
      'ep': 'ᴱ✶', 'mp': 'ᴹ✶', 'p': '✶', 'np': 'ᴺ✶', 't': 'T.', 'tel': 'Tel.', 'dor': 'Dor.', 'ilk': 'Ilk.',
      'nan': 'Nan.', 'van': 'Van.', 'av': 'Av.', 'dan': 'Dan.', 'eilk': 'ᴱIlk.', 'ed': 'ᴱD.', 'md': 'ᴹT.'}


class Graph:
    def __init__(self):
        g = graph()
        self.N, self.E, self.R, self.IDS = g['nodes'], g['edges'], g['rels'], g['ids']
        self.idx = {x: i for i, x in enumerate(self.IDS)}

    def mk(self, i):
        n = self.N[i]
        return MK.get(n['l'], n['l'] + '.')

    def fm(self, i):
        n = self.N[i]
        return ('√' if n['k'] == 'root' else '') + (n.get('sp') or n['f'])

    def lab(self, i):
        return f"{self.mk(i)} {self.fm(i)} «{(self.N[i].get('g') or '?')[:110]}» [{self.IDS[i]}]"
