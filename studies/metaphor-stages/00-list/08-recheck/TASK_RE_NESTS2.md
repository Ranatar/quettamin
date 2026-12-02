# Task: unexpected changes of meaning between Tolkien's conceptions

Eldamo gathers into one entry the forms of a word (or a root) from several of Tolkien's conceptions: early
(ᴱQ., G., ᴱ√, 1910s–20s), middle (ᴹQ., N., ᴹ√, the Etymologies, 1930s) and late (Q., S., √). Language
codes in the file: eq/g/ep = early, mq/n/mp = middle, q/s/p = late. /home/claude/ux_notes/re_nests2.txt has one
such nest per line: `LATE WORD «gloss» [page id] ⟵ FORM «gloss» [page id] | FORM «gloss» [page id] ...` —
the later word, then the earlier forms merged into it. In every line the glosses SHARE some word, but at least one form has a gloss mostly different from the later one
(a shared word plus other senses): a word may keep one sense while gaining or losing a surprising other one
(“land” → “land; people”), or the shared word may be a mere coincidence. Most lines are plain refinements; pick
only those where the change, despite the overlap, is surprising as a whole. Read the whole file (about 530 lines; Read tool, about 250 lines at a time, to the end).

Pick nests where the meaning moved in a surprising or telling way from one conception to another: Tolkien
reused a form for something quite different (a sense flips, narrows to something odd, jumps to another
sphere: "dwarf" → "elf", "gold" → "sun", "spider" → "dark"), or a root of one meaning became a root of
another. Skip near-synonyms or plain refinements ("hill" → "mound", "tree" → "birch"), glosses that only differ
in wording, and lines whose glosses are "?" or unclear. Expect perhaps 10–50 finds.

Write a JSON array to /home/claude/ux_notes/out_re_nests2.json, each element:
{"kind": "drift", "ids": ["<earliest form page id>", ..., "<latest page id>"]  (in order early → late),
 "ru": "<one sentence in natural literary Russian naming the forms with their conceptions and glosses, e.g.
        «Одна форма, три смысла: ᴱQ. nóre «земля, страна» в ранней концепции, ᴹQ. nóre «народ» в «Этимологиях» и
        Q. nórë «земля, народ» в поздней.»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; forms in Latin letters with markers ᴱQ., ᴹQ., Q., G., N., S., ᴱ√, ᴹ√, √.
Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply
with only the number of finds.


## Second look

This is a second look: a first pass over these candidates picked some and missed good ones (for instance a
pair of near-homophones Q. lúmë “time” ~ lúmë “darkness” went unnoticed). The candidates already in the list are
removed from the input. Read every line again with fresh eyes, to the end of the file. Do not re-propose earlier
finds: /home/claude/ux_notes/prev_finds.json is a list of the id sets of all earlier finds (picked or rejected);
skip a find whose set of ids equals one of them. This instruction overrides the expected count above: expect
perhaps 5–30 finds.
