"""Homonym analysis: homonymy by stage and language (per 1000 entries), striking coincidences, what later concepts
did with an earlier pair of homonyms (kept, split, dropped), and the unlinked roots. -> 06-homonyms/results.txt,
06-homonyms/final.json, mode/homonymsidates.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from collections import Counter, defaultdict
from pathlib import Path
from hom_run import load, cl
from hom_frame import norm, ancestors, stage, SKIP
from eldamo import root, byid, parent
H = HOM
from stats import sign
def later(i):
    """the nearest later-stage enclosing word (Eldamo nests a word's precursors inside it): walk up the nesting chain"""
    s = 'EML'.index(stage(byid[i].get('l')))
    while i in parent:
        i = parent[i]; t = stage(byid[i].get('l'))
        if t in 'EML' and 'EML'.index(t) > s: return i
    return None
if __name__ == '__main__':
    items = {i['card']: i for i in json.load(open(H / 'items.json'))}
    A = json.load(open(H / 'merged.json')); A.update(load(H / 'ann_ref.tsv'))
    if (H / 'adj_mine.tsv').exists(): A.update(load(H / 'adj_mine.tsv'))
    rows = [dict(items[c], rel=a[1], link=a[2], src=a[3], tgt=a[4], bright=a[5], motive=a[7]) for c, a in A.items()]
    json.dump(rows, open(H / 'final.json', 'w'), ensure_ascii=False)
    size = Counter()
    for w in root.iter('word'):
        if stage(w.get('l')) in 'EML' and (w.get('speech') or '') not in SKIP and w.get('gloss'): size[(stage(w.get('l')), (w.get('speech') or '').startswith('root'))] += 1
    S = [r for r in rows if r['type'] == 'same']; out = ['== Пары одной формы в одном языке (глоссы без общего слова)']
    for st in 'EML':
        for isroot in (False, True):
            R = [r for r in S if r['a']['st'] == st and (r['a']['kind'] == 'root') == isroot]; c = Counter(r['rel'] for r in R)
            hom = c['hom']; n = size[(st, isroot)]
            out.append(f"  {st} {'корни' if isroot else 'слова'}: пар {len(R)}; омонимов {hom} ({1000*hom/n:.1f} на 1000 статей из {n}), связанных значений {c['poly']+c['one']}, "
                       f"примечательных {sum(r['bright']=='y' for r in R)}")
    out.append('  по языкам (слова, n ≥ 20 пар): ' + '; '.join(
        f"{l} {Counter(r['rel'] for r in S if r['a']['l']==l)['hom']}/{sum(1 for r in S if r['a']['l']==l)}" for l, n in Counter(r['a']['l'] for r in S).most_common() if n >= 20))
    out.append('  род связи у связанных: ' + ', '.join(f'{k} {v}' for k, v in Counter(r['link'] for r in S if r['rel'] == 'poly').most_common()))
    out.append('\n== Что поздняя концепция сделала с омонимами ранней (оба члена пары имеют потомка в следующей концепции)')
    for st in 'EM':
        fate = Counter()
        for r in S:
            if r['a']['st'] != st or r['rel'] != 'hom': continue
            la, lb = later(r['a']['id']), later(r['b']['id'])
            if not la and not lb: fate['оба без продолжения'] += 1
            elif not la or not lb: fate['продолжен один'] += 1
            elif norm(byid[la].get('v')) == norm(byid[lb].get('v')): fate['остались омонимами'] += 1
            else: fate['разведены'] += 1
        out.append(f'  {st}: ' + ', '.join(f'{k} {v}' for k, v in fate.most_common()))
    # control: pairs of one form whose meanings are related — how often does a later concept keep them identical?
    from scipy.stats import fisher_exact
    tab = []
    for st in 'EM':
        row = []
        for hom in (True, False):
            k = n = 0
            for r in S:
                if r['a']['st'] != st or (r['rel'] == 'hom') != hom: continue
                la, lb = later(r['a']['id']), later(r['b']['id'])
                if la and lb: n += 1; k += norm(byid[la].get('v')) == norm(byid[lb].get('v'))
            row += [k, n - k]
        tab.append(row)
        out.append(f'  {st}: оба продолжены — одной формой остались омонимы {row[0]}/{row[0]+row[1]}, связанные значения {row[2]}/{row[2]+row[3]} '
                   f'(Фишер p = {fisher_exact([[row[0], row[1]], [row[2], row[3]]]).pvalue:.3f})')
    a = [sum(r[i] for r in tab) for i in range(4)]
    out.append(f'  вместе: омонимы {a[0]}/{a[0]+a[1]} ({100*a[0]/(a[0]+a[1]):.0f}%), связанные {a[2]}/{a[2]+a[3]} ({100*a[2]/(a[2]+a[3]):.0f}%), '
               f'p = {fisher_exact([[a[0], a[1]], [a[2], a[3]]]).pvalue:.4f}')
    out.append('\n== Корни без связи с другой концепцией и корень той же формы из другой концепции')
    RR = [r for r in rows if r['type'] == 'roots']
    for step in ('EM', 'ML', 'EL'):
        R = [r for r in RR if r['a']['st'] + r['b']['st'] == step]; c = Counter(cl([0, r['rel']]) for r in R)
        out.append(f'  {step}: {len(R)} пар — продолжение {c["rel"]}, омоним {c["hom"]}, неясно {c["e"]}')
    out.append('  продолжения: ' + '; '.join(f"{r['a']['v']} «{r['a']['gloss'][:25]}» → {r['b']['v']} «{r['b']['gloss'][:25]}» ({r['link']})" for r in RR if r['rel'] in ('poly', 'one')))
    U = json.load(open(UNEXPECTED))['entries']
    pairs_in = {frozenset(e['ids']) for e in U}; ids_in = {i for e in U for i in e['ids']}
    cands = [r for r in rows if (r['type'] == 'same' and r['rel'] == 'hom' and r['bright'] == 'y' and not any({r['a']['id'], r['b']['id']} <= p for p in pairs_in))
             or (r['type'] == 'roots' and r['rel'] == 'poly' and r['link'] not in ('der',) and not (r['a']['id'] in ids_in and r['b']['id'] in ids_in))]
    json.dump(cands, open(H / 'candidates.json', 'w'), ensure_ascii=False, indent=0)
    out.append(f"\n== Кандидаты в режим: примечательных омонимов не в списке {sum(r['type']=='same' for r in cands)}, продолжений корней {sum(r['type']=='roots' for r in cands)}")
    (H / 'results.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
