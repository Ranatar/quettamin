# Task: near-homophone roots with contrasting meanings

/home/claude/quettamin/studies/metaphor-stages/00-list/10-check/batches/roots.txt has one pair of Tolkien's roots per line (about 1165 lines): two roots of
the same conception (✶ / √ late, ᴹ✶ / ᴹ√ Etymologies, ᴱ✶ / ᴱ√ early, ᴺ✶ neo) whose forms are equal or differ only
in vowels, not linked to each other in Eldamo, with nothing in common in their glosses:
`MARK √FORM «gloss» [page id]  ~  MARK √FORM «gloss» [page id]`. Read the whole file (Read tool, about 300 lines at
a time, to the end).

Most pairs are plain homonyms of no interest (√PUL “swell” ~ √PIL “rob”). Pick only the pairs whose meanings stand
in a striking relation: opposites (“sing” ~ “be silent”, “light” ~ “dark”, “give” ~ “take”, “life” ~ “death”), a
near-pun or ironic contrast, or a relation a reader would enjoy noticing (“colour” ~ “disease”, a thing and its
counterpart in another sphere). Expect perhaps 10–40 finds. If a root occurs in several pairs, keep the best pair.

Write a JSON array to /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/out/roots.json, each element:
{"kind": "homophone", "ids": ["<page id>", "<page id>"],
 "ru": "<one sentence in natural literary Russian, e.g. «Цвет и болезнь — почти один корень: √KWIL «цвет» и √KWOL
        «болезнь».»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; roots with their markers as in the file (√, ᴹ√, ᴱ√, ᴺ√; write ✶ marks as √).
Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply with
only the number of finds.


## Check on today's graph

These lines are what the same cut gives on Quettamin's graph of today but did not give on the graph the list was
first made from (pages added, links changed). Read every line to the end of the file. The list itself is
/home/claude/quettamin/studies/metaphor-stages/00-list/../../../app/graph_unexpected.json — do not propose what it already says (search the page ids
there), nor the earlier finds listed in /home/claude/quettamin/studies/metaphor-stages/00-list/08-recheck/prev_finds.json (id sets). Page ids must be from the
lines. This overrides the expected count above: expect perhaps 0–30 finds.
