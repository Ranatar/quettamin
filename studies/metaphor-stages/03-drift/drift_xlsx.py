"""Drift workbook: summary (weighted formulas over the data sheet) and the full annotation -> 03-drift/drift.xlsx"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pathlib import Path
D = DRIFT
items = {i['card']: i for i in json.load(open(D / 'items.json')) + json.load(open(D / 'near' / 'items.json'))}; rows = json.load(open(D / 'rows.json'))
STEP = {'EM': 'ранняя → средняя', 'ML': 'средняя → поздняя', 'EL': 'ранняя → поздняя'}
KIND = {'word': 'слово', 'root': 'корень', 'name': 'имя'}
CLS = {'none': 'нет сдвига', 'shift': 'сдвиг', 'repl': 'замена', 'e': 'оценить нельзя'}
REL = {'same': 'то же', 'ref': 'носитель ↔ перевод', 'spec': 'сужение', 'gen': 'расширение', 'mtn': 'смежность', 'mph': 'сходство',
       'opp': 'противоположное', 'repl': 'замена', 'e': 'оценить нельзя'}
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
wb = Workbook(); S = wb.active; S.title = 'Смена значения — сводка'; T = wb.create_sheet('Смена значения — разметка')
cols = ['Карточка', 'Ранняя форма', 'Язык', 'Значение раньше', 'Поздняя форма', 'Язык', 'Значение позже', 'Шаг', 'Тип', 'Близкая пара', 'Вес',
        'Итог', 'Связь', 'Дистанция', 'Откуда', 'Куда', 'Параллель', 'Мотивировка', 'Источник ранней формы', 'Страница Eldamo (поздняя)']
T.append(cols)
for c in T[1]: c.font = hdr; c.fill = fill
for r in rows:
    i = items[r['card']]; e, l = i['early'], i['late']
    T.append([r['card'], e['v'], e['l'], e['gloss'], l['v'], l['l'], l['gloss'], STEP[r['step']], KIND[r['kind']], 'да' if r['near'] else 'нет',
              round(r['w'], 3), CLS[r['cls']], REL.get(r['rel'], r['rel']), None if r['dist'] == '-' else int(r['dist']),
              None if r['src'] == '-' else r['src'], None if r['tgt'] == '-' else r['tgt'], {'y': 'да', 'n': 'нет'}.get(r['par']), r['motive'] or None,
              r['cell'], f"https://eldamo.org/content/words/word-{l['id']}.html"])
T.freeze_panes = 'B2'
for col, w in zip('ABCDEFGHIJKLMNOPQRST', [8, 14, 5, 30, 14, 5, 30, 18, 8, 8, 6, 12, 16, 9, 7, 7, 9, 34, 12, 30]): T.column_dimensions[col].width = w
n = T.max_row; R = lambda c: f"'Смена значения — разметка'!${c}$2:${c}${n}"
S.append(['Смена значения одной формы между концепциями: 5875 пар Eldamo 0.8.14, размечены все (1605 с изменившейся глоссой и 4270 почти совпавших)'])
S['A1'].font = Font(bold=True, size=12)
S.append(['Доли — формулы по листу разметки (вес у всех пар 1); «оценить нельзя» исключено из знаменателя.'])
S.append([])
S.append(['Шаг / тип', 'Пар (вес)', 'Сдвиг', 'Замена', 'Далёкий сдвиг (≥2)', 'Из сдвигов: смежность', 'Из сдвигов: сходство'])
for c in S[S.max_row]: c.font = hdr; c.fill = fill
for st in STEP.values():
    for k in [None] + list(KIND.values()):
        cnd = f'{R("H")},"{st}"' + (f',{R("I")},"{k}"' if k else '')
        base = f'SUMIFS({R("K")},{cnd},{R("L")},"<>оценить нельзя")'
        sh = f'SUMIFS({R("K")},{cnd},{R("L")},"сдвиг")'
        S.append([st if not k else '   ' + k, f'=ROUND({base},0)', f'={sh}/{base}', f'=SUMIFS({R("K")},{cnd},{R("L")},"замена")/{base}',
                  f'=SUMIFS({R("K")},{cnd},{R("L")},"сдвиг",{R("N")},">=2")/{base}',
                  f'=COUNTIFS({cnd},{R("L")},"сдвиг",{R("M")},"смежность")/COUNTIFS({cnd},{R("L")},"сдвиг")',
                  f'=COUNTIFS({cnd},{R("L")},"сдвиг",{R("M")},"сходство")/COUNTIFS({cnd},{R("L")},"сдвиг")'])
        for x in S[S.max_row][2:7]: x.number_format = '0.0%'
S.append([])
for line in open(D / 'agreement.txt'): S.append(['Согласие двойных: ' + line.strip()])
S.append([]); S.append(['Полный вывод анализа (с доверительными интервалами) — 03-drift/results.txt'])
for line in open(D / 'results.txt'): S.append([line.rstrip()]); S.cell(S.max_row, 1).data_type = "s"  # «== …» is text, not a formula
S.column_dimensions['A'].width = 40
for c in 'BCDEFG': S.column_dimensions[c].width = 14
wb.save(D / 'drift.xlsx'); print(n)
