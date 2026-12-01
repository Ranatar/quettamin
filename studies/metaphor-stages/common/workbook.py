"""The study's shared workbook: every stage workbook gathered into one file, in stage order, with sheets renamed
so that each name says its stage (formulas follow the rename). -> report/metaphor-stages.xlsx
Run after the stage scripts *_xlsx.py / to_xlsx.py; this is the table of the study's Sheets artifact."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
import re
from copy import copy
from openpyxl import Workbook, load_workbook
PARTS = [  # file, [(sheet, new name)]
    (SAMPLE_DATA / 'metaphor-stages.xlsx', [('Сводка', 'Выборка — сводка'), ('Разметка', 'Выборка — разметка')]),
    (CENSUS / 'census.xlsx', [('Сплошная сводка', 'Перепись — сводка'), ('Сплошная разметка', 'Перепись — разметка'),
                              ('Кандидаты', 'Перепись — кандидаты')]),
    (DRIFT / 'drift.xlsx', [('Смена значения — сводка', None), ('Смена значения — разметка', None)]),
    (DRIFT / 'candidates.xlsx', [('Кандидаты — смена значения', 'Смена значения — кандидаты'), ('Проверка записей drift', None)]),
    (ROOTS / 'roottype.xlsx', [('Тип корня — сводка', None), ('Тип корня — пары', None)]),
    (NEO / 'neo.xlsx', [('Нео — сводка', None), ('Нео — разметка', None)]),
    (HOM / 'homonyms.xlsx', [('Омонимы — сводка', None), ('Омонимы — пары', None), ('Паронимы', None)]),
    (MODE / 'rejected.xlsx', [('Отвергнутое', None)]),
]
def retarget(f, ren):
    for old, new in ren.items():
        f = f.replace(f"'{old}'!", f"'{new}'!")
        f = re.sub(rf"(?<![\w'])({re.escape(old)})!", f"'{new}'!", f)
    return f
out = Workbook(); out.remove(out.active)
for path, sheets in PARTS:
    wb = load_workbook(path); ren = {s: n for s, n in sheets if n}
    for name, new in sheets:
        src = wb[name]; dst = out.create_sheet(new or name)
        for row in src.iter_rows():
            for c in row:
                if c.value is None and not c.has_style: continue
                formula = c.data_type == 'f' and isinstance(c.value, str)
                d = dst.cell(row=c.row, column=c.column, value=retarget(c.value, ren) if formula else c.value)
                if isinstance(c.value, str) and c.value.startswith('=') and not formula: d.data_type = 's'
                if c.has_style:
                    d.font = copy(c.font); d.fill = copy(c.fill); d.number_format = c.number_format; d.alignment = copy(c.alignment); d.border = copy(c.border)
                if c.hyperlink: d.hyperlink = copy(c.hyperlink)
        for k, cd in src.column_dimensions.items(): dst.column_dimensions[k].width = cd.width
        dst.freeze_panes = src.freeze_panes
        if src.auto_filter.ref: dst.auto_filter.ref = src.auto_filter.ref
out.save(ROOT / 'report' / 'metaphor-stages.xlsx')
print([(ws.title, ws.max_row) for ws in out])
