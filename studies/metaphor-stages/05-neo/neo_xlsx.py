"""Neo workbook: summary text and every annotated word (neo and the late Tolkien base) -> 05-neo/neo.xlsx"""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
F = json.load(open(NEO / 'final.json'))
TYPE = {'coined': 'сочинённое', 'reetym': 'новая этимология', 'regloss': 'новая глосса', 'tolkien': 'Толкин, поздн.'}
KIND = {'compound': 'сложение', 'derivative': 'производное корня', 'fromword': 'от слова'}
LANG = {'nq': 'ᴺQ.', 'ns': 'ᴺS.', 'q': 'Q.', 's': 'S.'}
hdr = Font(bold=True); fill = PatternFill('solid', fgColor='F3F3F3')
wb = Workbook(); S = wb.active; S.title = 'Нео — сводка'; T = wb.create_sheet('Нео — разметка')
T.append(['Язык', 'Форма', 'Глосса', 'Тип', 'Образование', 'Имя', 'Основа', 'Автор', 'Сдвиг 0–3', 'Механизм', 'Откуда', 'Куда',
          'Параллель', 'Мотив разметчика', 'Страница Eldamo'])
for c in T[1]: c.font = hdr; c.fill = fill
for r in F:
    T.append([LANG.get(r['l'], r['l']), r['v'], r['gloss'], TYPE.get(r['type'], r['type']), KIND.get(r['kind'], r['kind']),
              'да' if r.get('proper') else 'нет', '; '.join(r.get('base') or []), r.get('created') or '', r['leap'], r['mech'],
              r['src'], r['tgt'], r['par'], r.get('motive') or '', f"https://eldamo.org/content/words/word-{r['id']}.html"])
T.freeze_panes = 'C2'; T.auto_filter.ref = T.dimensions
for col, w in zip('ABCDEFGHIJKLMNO', [5, 14, 32, 16, 16, 5, 36, 22, 8, 9, 7, 7, 9, 44, 30]): T.column_dimensions[col].width = w
S.append([f'Нео-слова против поздних слов Толкина: {len(F)} слов Eldamo 0.8.14, разметка по схеме v2']); S['A1'].font = Font(bold=True, size=12)
S.append(['Новые глоссы неологизированных слов (57) размечены по схеме D отдельно: 05-neo/regloss_final.json.'])
S.append([])
for line in open(NEO / 'results.txt'): S.append([line.rstrip()]); S.cell(S.max_row, 1).data_type = "s"  # «== …» is text, not a formula
S.column_dimensions['A'].width = 150
wb.save(NEO / 'neo.xlsx'); print(T.max_row)
