# vendor/quettamar

`neo_roots.py` и `make_graph.py` из [Ranatar/quettamar](https://github.com/Ranatar/quettamar)
(коммит `cb584da`), **без изменений**. `shared/graph_page.py` запускает их при сборке на
`source/eldamo-data-*.xml.xz` (во временной папке) и кладёт полученный граф в основу
`app/graph.html`; Quettamin дописывает к нему только свои слова и связи (docs/how-it-works.md, §2.3).

Новая версия переносится копированием обоих файлов сюда (вместе с `graph_template.html`,
`graph_messages.json` и `data/unexpected.json` → `app/graph_unexpected.json`). Только стандартная
библиотека Python; © Ranatar, MIT, как и Quettamin ([LICENSE](../../LICENSE)).
