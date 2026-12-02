# Task: near-homophone roots with contrasting meanings

/home/claude/ux_notes/re_homophones_roots.txt has one pair of Tolkien's roots per line (about 1165 lines): two roots of
the same conception (✶ / √ late, ᴹ✶ / ᴹ√ Etymologies, ᴱ✶ / ᴱ√ early, ᴺ✶ neo) whose forms are equal or differ only
in vowels, not linked to each other in Eldamo, with nothing in common in their glosses:
`MARK √FORM «gloss» [page id]  ~  MARK √FORM «gloss» [page id]`. Read the whole file (Read tool, about 300 lines at
a time, to the end).

Most pairs are plain homonyms of no interest (√PUL “swell” ~ √PIL “rob”). Pick only the pairs whose meanings stand
in a striking relation: opposites (“sing” ~ “be silent”, “light” ~ “dark”, “give” ~ “take”, “life” ~ “death”), a
near-pun or ironic contrast, or a relation a reader would enjoy noticing (“colour” ~ “disease”, a thing and its
counterpart in another sphere). Expect perhaps 10–40 finds. If a root occurs in several pairs, keep the best pair.

Write a JSON array to /home/claude/ux_notes/out_re_homophones_roots.json, each element:
{"kind": "homophone", "ids": ["<page id>", "<page id>"],
 "ru": "<one sentence in natural literary Russian, e.g. «Цвет и болезнь — почти один корень: √KWIL «цвет» и √KWOL
        «болезнь».»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; roots with their markers as in the file (√, ᴹ√, ᴱ√, ᴺ√; write ✶ marks as √).
Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply with
only the number of finds.


## Second look

This is a second look: a first pass over these candidates picked some and missed good ones (for instance a
pair of near-homophones Q. lúmë “time” ~ lúmë “darkness” went unnoticed). The candidates already in the list are
removed from the input. Read every line again with fresh eyes, to the end of the file. Do not re-propose earlier
finds: /home/claude/ux_notes/prev_finds.json is a list of the id sets of all earlier finds (picked or rejected);
skip a find whose set of ids equals one of them. This instruction overrides the expected count above: expect
perhaps 5–30 finds.
