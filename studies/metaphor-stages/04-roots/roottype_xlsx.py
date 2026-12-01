"""Root-type workbook: summary text and all 819 root pairs with both types -> 04-roots/roottype.xlsx"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from pathlib import Path
R = ROOTS
F = json.load(open(R / 'final.json'))
TY = {'act': 'действие', 'qual': 'признак', 'thing': 'вещь', 'abst': 'отвлечённое', 'rel': 'отношение', 'e': 'оценить нельзя'}
STEP = {'EM': 'ранняя → средняя', 'ML': 'средняя → поздняя', 'EL': 'ранняя → поздняя'}
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
wb = Workbook(); S = wb.active; S.title = 'Тип корня — сводка'; T = wb.create_sheet('Тип корня — пары')
T.append(['Шаг', 'Корень раньше', 'Язык', 'Глосса раньше', 'Тип раньше', 'Корень позже', 'Язык', 'Глосса позже', 'Тип позже', 'Глосса почти та же', 'Страница Eldamo (поздний)'])
for c in T[1]: c.font = hdr; c.fill = fill
for p in F['pairs']:
    T.append([STEP[p['step']], p['ev'], p['el'], p['eg'], TY[p['te']], p['lv'], p['ll'], p['lg'], TY[p['tl']], 'да' if p['near'] else 'нет',
              f"https://eldamo.org/content/words/word-{p['lid']}.html"])
T.freeze_panes = 'B2'
for col, w in zip('ABCDEFGHIJK', [18, 12, 5, 34, 12, 12, 5, 34, 12, 9, 30]): T.column_dimensions[col].width = w
S.append(['Тип корня в каждой концепции: все 819 пар корней, связанных в Eldamo 0.8.14; 1081 глосса, разметка по схеме R']); S['A1'].font = Font(bold=True, size=12)
S.append([])
for line in open(R / 'results.txt'): S.append([line.rstrip()]); S.cell(S.max_row, 1).data_type = "s"  # «== …» is text, not a formula
S.column_dimensions['A'].width = 120
wb.save(R / 'roottype.xlsx'); print(T.max_row)
