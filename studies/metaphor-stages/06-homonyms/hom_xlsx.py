"""Homonym workbook: summary text, all annotated pairs of one form, the paronyms by sound law -> 06-homonyms/homonyms.xlsx"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from eldamo import LAB
F = json.load(open(HOM / 'final.json'))
P = HOM / 'paronyms'; PI = json.load(open(P / 'items.json')); PA = json.load(open(P / 'merged.json'))
for c, v in json.load(open(P / 'adjudicate.json')).items():   # one double left: the readings differ only in «striking»
    PA[c] = v[0][:5] + ['спорно'] + v[0][6:7] + [v[1][7]]
REL = {'one': 'одно значение', 'poly': 'связанные значения', 'hom': 'омонимы', 'e': 'оценить нельзя'}
TYPE = {'same': 'одна форма в языке', 'roots': 'корень без связи ~ корень другой концепции'}
ST = {'E': 'ранняя', 'M': 'средняя', 'L': 'поздняя'}
URL = 'https://eldamo.org/content/words/word-{}.html'
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
wb = Workbook(); S = wb.active; S.title = 'Омонимы — сводка'
T = wb.create_sheet('Омонимы — пары'); Q = wb.create_sheet('Паронимы')
def head(ws, cols, widths):
    ws.append(cols)
    for c in ws[1]: c.font = hdr; c.fill = fill
    for i, w in enumerate(widths): ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = 'B2'
head(T, ['Карточка', 'Вид пары', 'Концепция', 'Язык A', 'Форма A', 'Глосса A', 'Язык B', 'Форма B', 'Глосса B', 'Отношение', 'Связь',
         'Примечательно', 'Мотив разметчика', 'Страница A', 'Страница B'], [9, 22, 9, 6, 12, 30, 6, 12, 30, 18, 7, 8, 40, 26, 26])
for r in F:
    a, b = r['a'], r['b']
    T.append([r['card'], TYPE.get(r['type'], r['type']), ST.get(a['st'], a['st']), LAB.get(a['l'], a['l']), a['v'], a['gloss'],
              LAB.get(b['l'], b['l']), b['v'], b['gloss'], REL.get(r['rel'], r['rel']), r['link'], 'да' if r['bright'] == 'y' else 'нет',
              r.get('motive') or '', URL.format(a['id']), URL.format(b['id'])])
T.auto_filter.ref = T.dimensions
head(Q, ['Карточка', 'Концепция', 'Язык', 'Форма A', 'Глосса A', 'Форма B', 'Глосса B', 'Звуковой закон', 'Отношение', 'Связь',
         'Примечательно', 'Мотив разметчика', 'Страница A', 'Страница B'], [9, 9, 6, 12, 30, 12, 30, 46, 18, 7, 8, 40, 26, 26])
ERA = {'early': 'ранняя', 'middle': 'средняя', 'late': 'поздняя'}
for i in PI:
    a, b = i['a'], i['b']; v = PA.get(i['card'], [''] * 8)
    Q.append([i['card'], ERA.get(i['era'], i['era']), LAB.get(a['l'], a['l']), a['v'], a['gloss'], b['v'], b['gloss'], i['rule'],
              REL.get(v[1], v[1]), v[2], {'y': 'да', 'n': 'нет'}.get(v[5], v[5]), v[7], URL.format(a['id']), URL.format(b['id'])])
Q.auto_filter.ref = Q.dimensions
S.append([f'Омонимы и паронимы Eldamo 0.8.14: {len(F)} пар одной формы, {len(PI)} пар паронимов по звуковым законам; схема H'])
S['A1'].font = Font(bold=True, size=12); S.append([])
for line in open(HOM / 'results.txt'): S.append([line.rstrip()]); S.cell(S.max_row, 1).data_type = "s"  # «== …» is text, not a formula
S.column_dimensions['A'].width = 150
wb.save(HOM / 'homonyms.xlsx'); print(T.max_row, Q.max_row)
