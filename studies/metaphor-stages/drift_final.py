"""Final drift annotation: merged + my adjudication -> drift/final.json"""
import json
from pathlib import Path
from drift_agree import load
D = Path(__file__).resolve().parent / 'drift'
if __name__ == '__main__':
    M = json.load(open(D / 'merged.json')); M.update(load(D / 'adj_mine.tsv'))
    assert len(M) == len(json.load(open(D / 'items.json')))
    json.dump(M, open(D / 'final.json', 'w'), ensure_ascii=False); print(len(M))
