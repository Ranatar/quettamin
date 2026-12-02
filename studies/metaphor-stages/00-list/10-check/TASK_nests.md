# Task: unexpected changes of meaning between Tolkien's conceptions

Eldamo gathers into one entry the forms of a word (or a root) from several of Tolkien's conceptions: early
(ᴱQ., G., ᴱ√, 1910s–20s), middle (ᴹQ., N., ᴹ√, the Etymologies, 1930s) and late (Q., S., √). Language
codes in the file: eq/g/ep = early, mq/n/mp = middle, q/s/p = late. /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/batches/nests.txt has one
such nest per line: `LATE WORD «gloss» [page id] ⟵ FORM «gloss» [page id] | FORM «gloss» [page id] ...` —
the later word, then the earlier forms merged into it. Every line has at least one form whose gloss shares no
word with the later gloss. Read the whole file (about 700 lines; Read tool, about 250 lines at a time, to the end).

Pick nests where the meaning moved in a surprising or telling way from one conception to another: Tolkien
reused a form for something quite different (a sense flips, narrows to something odd, jumps to another
sphere: "dwarf" → "elf", "gold" → "sun", "spider" → "dark"), or a root of one meaning became a root of
another. Skip near-synonyms or plain refinements ("hill" → "mound", "tree" → "birch"), glosses that only differ
in wording, and lines whose glosses are "?" or unclear. Expect perhaps 40–100 finds.

Write a JSON array to /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/out/nests.json, each element:
{"kind": "drift", "ids": ["<earliest form page id>", ..., "<latest page id>"]  (in order early → late),
 "ru": "<one sentence in natural literary Russian naming the forms with their conceptions and glosses, e.g.
        «Одна форма, три смысла: ᴱQ. nóre «земля, страна» в ранней концепции, ᴹQ. nóre «народ» в «Этимологиях» и
        Q. nórë «земля, народ» в поздней.»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; forms in Latin letters with markers ᴱQ., ᴹQ., Q., G., N., S., ᴱ√, ᴹ√, √.
Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply
with only the number of finds.


## Check on today's graph

These lines are what the same cut gives on Quettamin's graph of today but did not give on the graph the list was
first made from (pages added, links changed). Read every line to the end of the file. The list itself is
/home/claude/quettamin/studies/metaphor-stages/00-list/../../../app/graph_unexpected.json — do not propose what it already says (search the page ids
there), nor the earlier finds listed in /home/claude/quettamin/studies/metaphor-stages/00-list/08-recheck/prev_finds.json (id sets). Page ids must be from the
lines. This overrides the expected count above: expect perhaps 0–30 finds.
