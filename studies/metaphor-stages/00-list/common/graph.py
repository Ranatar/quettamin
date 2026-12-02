"""Shared code of 00-list: the graph of quettamar as it was when a batch was made, the words of a gloss, markers.

The batches were cut from the graph page of quettamar (index.html, the data in <script id="graph-data">) of the
commit named in each stage's README; `graph(commit)` takes it from the quettamar clone (QUETTAMAR, as in
common/paths.py of the study) with `git show`, and `listed(commit)` the list of that commit."""
import json, re, os, subprocess, unicodedata
from pathlib import Path

STUDY = Path(__file__).resolve().parents[2]          # studies/metaphor-stages
REPO = STUDY.parents[1]                              # the Quettamin clone
QUETTAMAR = Path(os.environ.get('QUETTAMAR', REPO.parent / 'quettamar'))
LIST = Path(__file__).resolve().parents[1]           # 00-list


def show(commit, path):
    return subprocess.run(['git', '-C', str(QUETTAMAR), 'show', f'{commit}:{path}'], check=True,
                          capture_output=True).stdout.decode('utf-8')


def graph(commit):
    html = show(commit, 'index.html')
    return json.loads(re.search(r'id="graph-data">(.*?)</script>', html, re.S).group(1).replace('<\\/', '</'))


def listed(commit):
    return json.loads(show(commit, 'data/unexpected.json'))['entries']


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
    def __init__(self, commit):
        g = graph(commit)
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
