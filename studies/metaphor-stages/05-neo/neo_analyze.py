"""Neo analysis: coined neologisms and re-etymologized words against Tolkien's late words (census), by kind,
coiner, Eldamo version and domain (direct standardization to the late domain mix). -> 05-neo/results.txt, 05-neo/final.json"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json, random
from collections import Counter, defaultdict
from pathlib import Path
N = NEO
rnd = random.Random(13)
def load(f): return {l.split('\t')[0]: (l.rstrip('\n').split('\t') + [''] * 8)[:8] for l in open(f) if l.strip()}
SH = lambda r: r['leap'] not in ('0', 'e'); BOLD = lambda r: r['leap'] in ('2', '3')
def rate(R, f):
    R = [r for r in R if r['leap'] != 'e']
    if not R: return float('nan'), float('nan'), float('nan'), 0
    v = sorted(100 * sum(f(x) for x in S) / len(S) for S in (rnd.choices(R, k=len(R)) for _ in range(600)))
    return 100 * sum(f(x) for x in R) / len(R), v[15], v[584], len(R)
def line(name, R):
    s, lo, hi, n = rate(R, SH); b, blo, bhi, _ = rate(R, BOLD)
    sh = [r for r in R if SH(r)]; m = Counter(r['mech'] for r in sh); k = len(sh) or 1
    return (f'  {name:30} n={n:5}  сдвиг {s:4.1f}% [{lo:4.1f}–{hi:4.1f}]  смелый {b:4.1f}% [{blo:3.1f}–{bhi:3.1f}]  | среди сдвигов: '
            f"образ {100*m['img']/k:3.0f}%  метафора {100*(m['mph-s']+m['mph-q']+m['mph-f'])/k:3.0f}%  метонимия {100*m['mtn']/k:3.0f}%  "
            f"признак {100*m['feat']/k:3.0f}%  параллель {100*sum(r['par']=='y' for r in sh)/k:3.0f}%")
if __name__ == '__main__':
    F = {f"{i['type']}:{i['id']}": i for i in json.load(open(N / 'frame.json')) if i['type'] in ('coined', 'reetym', 'tolkien')}
    A = json.load(open(N / 'merged.json')); A.update(load(N / 'adj_mine.tsv'))
    rows = []
    for k, i in F.items():
        a = A[k]; rows.append(i | dict(leap=a[1], mech=a[2], src=a[3], tgt=a[4], par=a[5], motive=a[7], dom=(i['cat'] or '??')[:2]))
    json.dump(rows, open(N / 'final.json', 'w'), ensure_ascii=False)
    import pickle
    W, _ = pickle.load(open(WORDS, 'rb'))
    L = [dict(c, dom=(W[c['id']].get('cat') or '??')[:2]) for c in json.load(open(CENSUS / 'final.json')) if c['st'] == 'L']
    out = ['== Нео против поздних слов Толкина (те же схема и проверочные карточки; мост к переписи κ — в agreement.txt)']
    for kind in ('compound', 'derivative'):
        for prop in (False, True):
            tl = [r for r in L if r['kind'] == kind and r['proper'] == prop]
            nc = [r for r in rows if r['type'] == 'coined' and r['kind'] == kind and r['proper'] == prop]
            lab = {'compound': 'сложения', 'derivative': 'производные корня'}[kind] + (', имена' if prop else '')
            out.append(line(f'Толкин, поздн.: {lab}', tl)); out.append(line(f'нео сочинённые: {lab}', nc))
    out.append(line('Толкин, поздн.: от слова', [r for r in rows if r['type'] == 'tolkien']))
    out.append(line('нео сочинённые: от слова', [r for r in rows if r['type'] == 'coined' and r['kind'] == 'fromword']))
    out.append('\n== С поправкой на предметную область (нарицательные сложения и производные; доли нео, перевзвешенные на смесь областей Толкина)')
    for kind in ('compound', 'derivative'):
        tl = [r for r in L if r['kind'] == kind and not r['proper'] and r['leap'] != 'e']
        nc = [r for r in rows if r['type'] == 'coined' and r['kind'] == kind and not r['proper'] and r['leap'] != 'e']
        wt = Counter(r['dom'] for r in tl); byd = defaultdict(list)
        for r in nc: byd[r['dom']].append(r)
        doms = [d for d in wt if len(byd[d]) >= 5]; tot = sum(wt[d] for d in doms)
        for name, f in (('сдвиг', SH), ('смелый', BOLD)):
            adj = sum(wt[d] / tot * 100 * sum(f(r) for r in byd[d]) / len(byd[d]) for d in doms)
            tld = 100 * sum(f(r) for r in tl if r['dom'] in doms) / sum(1 for r in tl if r['dom'] in doms)
            out.append(f'  {kind:10} {name:7}: Толкин {tld:4.1f}%, нео перевзвешенно {adj:4.1f}% (областей {len(doms)}, покрыто {100*tot/len(tl):.0f}% слов Толкина)')
        top = Counter(r['dom'] for r in nc).most_common(6); out.append('    чаще всего у нео: ' + ', '.join(f'{d} {n}' for d, n in top)
                                                                        + ' | у Толкина: ' + ', '.join(f'{d} {n}' for d, n in Counter(r['dom'] for r in tl).most_common(6)))
    out.append('\n== По авторам (сочинённые нарицательные, n ≥ 60)')
    C = [r for r in rows if r['type'] == 'coined' and not r['proper']]
    au = Counter((r['created'].split(',')[0] or '(не указан)') for r in C)
    for a, n in au.most_common():
        if n >= 60: out.append(line(a, [r for r in C if (r['created'].split(',')[0] or '(не указан)') == a]))
    out.append('\n== По версии Eldamo, в которой форма появилась (сочинённые нарицательные)')
    vb = lambda v: '0.6.x' if v.startswith('0.6') else '0.7.x' if v.startswith('0.7') else '0.8.x' if v.startswith('0.8') else '?'
    for v in ('0.6.x', '0.7.x', '0.8.x'): out.append(line(v, [r for r in C if vb(r['version']) == v]))
    out.append('\n== Неологизированные с новой этимологией (слово Толкина, приписанное другому корню или основе)')
    RE = [r for r in rows if r['type'] == 'reetym']
    out.append(line('все', RE)); out.append(line('у Толкина этимологии не было', [r for r in RE if not r['pbase']]))
    out.append(line('у Толкина была другая', [r for r in RE if r['pbase']]))
    G = json.load(open(N / 'regloss_final.json'))
    out.append(f"\n== Неологизированные с новой глоссой (схема D, n={len(G)}): " + ', '.join(f'{k} {v}' for k, v in Counter(
        g['ann'][1] + ('' if g['ann'][1] in ('repl', 'e') else ' ' + g['ann'][2]) for g in G.values()).most_common()))
    out.append('\n== Смелые нео-образы (балл 2–3), сочинённые и переэтимологизированные')
    for r in sorted([r for r in rows if r['type'] != 'tolkien' and BOLD(r)], key=lambda r: (r['type'], r['v'])):
        out.append(f"  {r['type'][:2]} {r['l']} {r['v']} «{r['gloss'][:40]}» ⟵ {' + '.join(r['base'])[:70]} | {r['leap']} {r['mech']} | {r['motive'][:60]} | {r['created'][:20]}")
    (N / 'results.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
