import json
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pathlib import Path
DATA = Path(__file__).resolve().parent / 'data'
ROOT = Path(__file__).resolve().parents[2]
S = {s['card']: s for s in json.load(open(DATA / 'sample.json'))}
A = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(DATA / 'ann.tsv')}
B = {l.split('\t')[0]: l.rstrip('\n').split('\t') for l in open(DATA / 'ann_agent.tsv')}
N = dict(l.rstrip('\n').split('\t') for l in open(DATA / 'notes_cls.tsv'))
U = json.load(open(ROOT / 'app' / 'graph_unexpected.json'))['entries']
inU = {i for e in U for i in e['ids']}
STN = {'E': 'ранняя', 'M': 'средняя', 'L': 'поздняя'}
MECH = {'id': 'нет сдвига', 'spec': 'сужение', 'gen': 'расширение', 'feat': 'по признаку', 'mtn': 'метонимия', 'mph-s': 'метафора: форма',
        'mph-q': 'метафора: качество', 'mph-f': 'метафора: функция', 'img': 'образное сложение', 'neg': 'образ через отрицание', 'snd': 'звукоподражание'}
EXPL = {'T': 'Толкин', 'S': 'Штрак (толкование)', 'D': 'заметка без мотивировки', '-': 'нет заметки', '': ''}
wb = Workbook()
ws = wb.active; ws.title = 'Сводка'
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
D = wb.create_sheet('Разметка')
cols = ['Карточка', 'Форма', 'Язык', 'Глосса', 'Основа (корень / части)', 'Сдвиг 0–3', 'Механизм', 'Откуда', 'Куда', 'Параллель в ест. языках',
        'Стадия', 'Источник', 'Страт', 'Тип', 'Заметка Штрака', 'Объяснение сдвига', '(lit.) Толкина', 'В списке неожиданных', 'Второй разметчик: сдвиг', 'Второй разметчик: механизм', 'Страница Eldamo']
D.append(cols)
for c in D[1]: c.font = hdr; c.fill = fill
for k in sorted(A):
    s, a = S[k], A[k]; b = B.get(k)
    leap = a[1] if a[1] == 'x' else int(a[1])
    D.append([k, s['v'], s['l'], s['fullgloss'], ' + '.join(s['base']), leap, MECH.get(a[2], a[2]), a[3] if a[3] != '-' else None, a[4] if a[4] != '-' else None,
              {'y': 'да', 'n': 'нет'}.get(a[5]), STN[s['st']], s['cell'], 'имя' if s['stratum'] == 'name' else 'нарицательное',
              'сложение' if s['kind'] == 'compound' else 'производное', 'да' if s['notes'] else 'нет',
              EXPL.get(N.get(k, '')) if (a[1] not in '0x') else None, 'да' if s['lit'] else 'нет', 'да' if s['id'] in inU else 'нет',
              (b[1] if b[1] == 'x' else int(b[1])) if b else None, MECH.get(b[2], b[2]) if b else None,
              f"https://eldamo.org/content/words/word-{s['id']}.html"])
D.freeze_panes = 'B2'
for col, w in zip('ABCDEFGHIJKLMNOPQRSTU', [9, 14, 6, 34, 40, 9, 18, 8, 8, 10, 10, 13, 13, 12, 10, 20, 10, 12, 12, 18, 30]):
    D.column_dimensions[col].width = w
n = D.max_row
R = lambda c: f"Разметка!${c}$2:${c}${n}"
ws.append(['Метафоричность по концептуальным стадиям: слепая разметка 540 слов Eldamo 0.8.14 (без нео-слов)'])
ws['A1'].font = Font(bold=True, size=12)
ws.append(['Доли считаются формулами по листу «Разметка»; x (оценить нельзя) из знаменателя исключён.'])
ws.append([])
ws.append(['Нарицательные слова', 'Слов', 'Сдвиг ≥1', 'Смелый ≥2'])
for c in ws[4]: c.font = hdr; c.fill = fill
def row(label, conds):
    cnd = ','.join(f'{R(c)},"{v}"' for c, v in conds)
    ws.append([label, f'=COUNTIFS({cnd},{R("F")},"<>x")', f'=COUNTIFS({cnd},{R("F")},">=1")/COUNTIFS({cnd},{R("F")},"<>x")',
               f'=COUNTIFS({cnd},{R("F")},">=2")/COUNTIFS({cnd},{R("F")},"<>x")'])
for st in ['ранняя', 'средняя', 'поздняя']:
    row(st, [('K', st), ('M', 'нарицательное')])
for cell in ['QL', 'GL', 'PME', 'LT/PE13-16', 'Ety', 'M-прочее', 'WPP', 'LotR/S/UT', 'поздние эссе']:
    row('   ' + cell, [('L', cell), ('M', 'нарицательное')])
ws.append([])
ws.append(['Имена собственные', 'Слов', 'Сдвиг ≥1', 'Смелый ≥2'])
for c in ws[ws.max_row]: c.font = hdr; c.fill = fill
for st in ['ранняя', 'средняя', 'поздняя']:
    row(st, [('K', st), ('M', 'имя')])
ws.append([])
ws.append(['Нарицательные: с заметкой Штрака и без', 'Слов', 'Сдвиг ≥1', 'Смелый ≥2'])
for c in ws[ws.max_row]: c.font = hdr; c.fill = fill
for st in ['ранняя', 'средняя', 'поздняя']:
    for nb in ['да', 'нет']:
        row(f'{st}, заметка {nb}', [('K', st), ('M', 'нарицательное'), ('O', nb)])
pct_rows = []
for c in ws.iter_rows(min_row=5):
    for x in c[2:4]:
        x.number_format = '0%'
ws.append([])
rows = json.load(open(DATA / 'rows.json'))
SH = [r for r in rows if r['leap'] >= 1]
ws.append(['Среди сдвигов (все страты; посчитано скриптом)', 'ранняя', 'средняя', 'поздняя'])
for c in ws[ws.max_row]: c.font = hdr; c.fill = fill
def share(p):
    out = []
    for st in 'EML':
        R2 = [r for r in SH if r['st'] == st]; out.append(sum(1 for r in R2 if p(r)) / len(R2))
    return out
ws.append(['число сдвигов'] + [sum(1 for r in SH if r['st'] == st) for st in 'EML'])
lines = [('цель — природа (PW, AV, AN)', lambda r: r['tgt'] in ('PW', 'AV', 'AN')),
         ('цель — люди, общество, вера (MK, SO, RB)', lambda r: r['tgt'] in ('MK', 'SO', 'RB')),
         ('цель абстрактна (EM, MT, LM, SO, LJ, RB, GR)', lambda r: r['tgt'] in {'EM', 'MT', 'LM', 'SO', 'LJ', 'RB', 'GR'}),
         ('по признаку', lambda r: r['mech'] == 'feat'), ('метонимия', lambda r: r['mech'] == 'mtn'),
         ('метафора (форма, качество, функция)', lambda r: r['mech'].startswith('mph')), ('образное сложение', lambda r: r['mech'] == 'img'),
         ('есть параллель в естественных языках', lambda r: r['par'] == 'y'),
         ('объяснение Толкина в заметке', lambda r: r['ncls'] == 'T'), ('толкование Штрака', lambda r: r['ncls'] == 'S'),
         ('нет заметки', lambda r: r['ncls'] == '-'), ('слово есть в списке неожиданных этимологий', lambda r: r['inU'])]
for lab, p in lines:
    ws.append([lab] + share(p))
    for x in ws[ws.max_row][1:4]: x.number_format = '0%'
ws.append([])
ws.append(['Согласие со вторым разметчиком (81 карточка): сдвиг есть/нет — 79%, κ 0,60; балл 0–3 — 74%, κ 0,53; механизм — 65%, κ 0,44; «куда» — κ 0,87; «откуда» — κ 0,77.'])
ws.column_dimensions['A'].width = 48
for c in 'BCD': ws.column_dimensions[c].width = 12
wb.save(DATA / DATA / 'metaphor-stages.xlsx'); print(n, ws.max_row)
