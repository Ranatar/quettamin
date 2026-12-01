"""Shared statistics and tsv loading."""
from collections import Counter
from math import comb
def load(f, n=8):
    """card -> its fields (padded to n) from a tab-separated annotation file"""
    return {l.split('\t')[0]: (l.rstrip('\n').split('\t') + [''] * n)[:n] for l in open(f) if l.strip()}
def kappa(a, b):
    """observed agreement and Cohen's κ of two parallel label lists"""
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b); pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0
def sign(a, b):
    """two-sided exact sign test"""
    n = a + b; k = max(a, b); return min(1.0, 2 * sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n) if n else 1.0
