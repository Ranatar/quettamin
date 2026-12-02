"""Census workbook: summary (formulas over the data sheet), full annotation, candidates -> 02-census/census.xlsx"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pathlib import Path
C = CENSUS
U = json.load(open(ROOT / '00-survey' / 'list-1077' / 'graph_unexpected.json'))['entries']   # the list before the study
inU = {i for e in U for i in e['ids']}
frame = {i['id']: i for i in json.load(open(FRAME))}
F = json.load(open(C / 'final.json'))
STN = {'E': 'ранняя', 'M': 'средняя', 'L': 'поздняя'}
MECH = {'id': 'нет сдвига', 'spec': 'сужение', 'gen': 'расширение', 'feat': 'по признаку', 'mtn': 'метонимия', 'mph-s': 'метафора: форма',
        'mph-q': 'метафора: качество', 'mph-f': 'метафора: функция', 'img': 'образное сложение', 'neg': 'образ через отрицание', 'snd': 'звукоподражание'}
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
wb = Workbook(); S = wb.active; S.title = 'Сплошная сводка'
D = wb.create_sheet('Сплошная разметка')
cols = ['Форма', 'Язык', 'Глосса', 'Основа', 'Сдвиг 0–3', 'Механизм', 'Откуда', 'Куда', 'Параллель', 'Мотивировка', 'Стадия', 'Источник',
        'Страт', 'Тип', 'Заметка Штрака', 'Как получено', 'В списке неожиданных', 'Страница Eldamo']
D.append(cols)
for c in D[1]: c.font = hdr; c.fill = fill
for r in F:
    leap = r['leap'] if r['leap'] == 'e' else int(r['leap'])
    D.append([r['v'], r['l'], r['gloss'], ' + '.join(frame[r['id']]['base']), leap, MECH.get(r['mech'], r['mech']), r['src'] if r['src'] != '-' else None,
              r['tgt'] if r['tgt'] != '-' else None, {'y': 'да', 'n': 'нет'}.get(r['par']), r['motive'] or None, STN[r['st']], r['cell'],
              'имя' if r['proper'] else 'нарицательное', 'сложение' if r['kind'] == 'compound' else 'производное', 'да' if r['notes'] else 'нет',
              r['how'], 'да' if r['id'] in inU else 'нет', f"https://eldamo.org/content/words/word-{r['id']}.html"])
D.freeze_panes = 'B2'
for col, w in zip('ABCDEFGHIJKLMNOPQR', [14, 6, 34, 40, 9, 18, 8, 8, 9, 34, 10, 13, 13, 12, 10, 11, 12, 30]): D.column_dimensions[col].width = w
n = D.max_row
R = lambda c: f"'Сплошная разметка'!${c}$2:${c}${n}"
S.append(['Сплошная разметка: все 9820 производных и сложений Eldamo 0.8.14 без нео-слов, схема v2']); S['A1'].font = Font(bold=True, size=12)
S.append(['Доли — формулы по листу «Сплошная разметка»; e (оценить нельзя) исключено из знаменателя.'])
S.append([])
def block(title, rows):
    S.append([title, 'Слов', 'Сдвиг ≥1', 'Смелый ≥2'])
    for c in S[S.max_row]: c.font = hdr; c.fill = fill
    for label, conds in rows:
        cnd = ','.join(f'{R(c)},"{v}"' for c, v in conds)
        base = f'COUNTIFS({cnd},{R("E")},"<>e")'
        S.append([label, f'={base}', f'=COUNTIFS({cnd},{R("E")},">=1")/{base}', f'=COUNTIFS({cnd},{R("E")},">=2")/{base}'])
        for x in S[S.max_row][2:4]: x.number_format = '0.0%'
    S.append([])
block('Нарицательные', [(st, [('K', st), ('M', 'нарицательное')]) for st in STN.values()] +
      [('   ' + c, [('L', c), ('M', 'нарицательное')]) for c in ['QL', 'GL', 'PME', 'LT/PE13-16', 'Ety', 'M-прочее', 'WPP', 'LotR/S/UT', 'поздние эссе', 'L-прочее']])
block('Имена', [(st, [('K', st), ('M', 'имя')]) for st in STN.values()])
block('Нарицательные: с заметкой Штрака и без', [(f'{st}, заметка {nb}', [('K', st), ('M', 'нарицательное'), ('O', nb)]) for st in STN.values() for nb in ('да', 'нет')])
for line in open(C / 'agreement.txt'): S.append([line.strip()]); S.cell(S.max_row, 1).data_type = "s"  # «== …» is text, not a formula
S.column_dimensions['A'].width = 52
for c in 'BCD': S.column_dimensions[c].width = 12
K = wb.create_sheet('Кандидаты')
K.append(['Смелые сдвиги (балл 2–3), которых нет в режиме неожиданных этимологий. Часть — ошибки данных (слитые корни): проверять по Eldamo.'])
rows = [l.rstrip('\n').split('\t') for l in open(C / 'candidates.tsv')]
K.append(['Форма', 'Язык', 'Глосса', 'Основа', 'Балл', 'Механизм', 'Откуда', 'Куда', 'Параллель', 'Мотивировка', 'Стадия', 'Источник', 'Страница Eldamo'])
for c in K[2]: c.font = hdr; c.fill = fill
for r in rows[1:]:
    K.append([r[2], r[1], r[3], r[4], int(r[5]), MECH.get(r[6], r[6]), r[7], r[8], {'y': 'да', 'n': 'нет'}.get(r[9]), r[10] or None, STN[r[11]], r[12],
              f'https://eldamo.org/content/words/word-{r[0]}.html'])
for col, w in zip('ABCDEFGHIJKLM', [14, 6, 34, 40, 6, 18, 8, 8, 9, 34, 10, 13, 30]): K.column_dimensions[col].width = w
wb.save(C / 'census.xlsx'); print(n, K.max_row)
