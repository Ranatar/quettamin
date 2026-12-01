"""Final drift annotation: merged + my adjudication -> 03-drift/final.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from pathlib import Path
from drift_agree import load
D = DRIFT
if __name__ == '__main__':
    M = json.load(open(D / 'merged.json')); M.update(load(D / 'adj_mine.tsv'))
    assert len(M) == len(json.load(open(D / 'items.json')))
    json.dump(M, open(D / 'final.json', 'w'), ensure_ascii=False); print(len(M))
