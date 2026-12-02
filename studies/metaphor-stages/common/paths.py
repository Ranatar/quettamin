"""Where everything lives. Each script puts this folder on sys.path (see the line at its top) and imports from here.
The unexpected-etymology list is read from Quettamin's own copy (app/graph_unexpected.json, the same file as
quettamar's data/unexpected.json). QUETTAMAR — a clone of Ranatar/quettamar, needed only by mode/*_apply.py, which
write the accepted entries into the list there; by default the folder next to the Quettamin clone, or set the
QUETTAMAR environment variable."""
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]          # studies/metaphor-stages
REPO = ROOT.parents[1]                              # the Quettamin clone
SOURCE_XML = REPO / 'source' / 'eldamo-data-0.8.14.xml.xz'
QUETTAMAR = Path(os.environ.get('QUETTAMAR', REPO.parent / 'quettamar'))
GRAPH_UNEXPECTED = REPO / 'app' / 'graph_unexpected.json'
UNEXPECTED = GRAPH_UNEXPECTED                       # the list (Quettamin's copy of quettamar's data/unexpected.json)
COMMON = ROOT / 'common'
WORDS = COMMON / 'words.pkl'                        # prepare.py (not in git)
FRAME = COMMON / 'frame.json'                       # frame.py (not in git)
SAMPLE = ROOT / '01-sample'; SAMPLE_DATA = SAMPLE / 'data'
CENSUS = ROOT / '02-census'
DRIFT = ROOT / '03-drift'
ROOTS = ROOT / '04-roots'
NEO = ROOT / '05-neo'
HOM = ROOT / '06-homonyms'
MODE = ROOT / 'mode'
