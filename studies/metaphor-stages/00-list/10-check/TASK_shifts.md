# Task: shifts of meaning from a root

/home/claude/quettamin/studies/metaphor-stages/00-list/10-check/batches/shifts.txt has derivations of Tolkien's roots, in two formats:
- `S12 √ROOT(lang) «root gloss» → lang. form, lang. form «gloss» [root id] [word id] ...` — words whose gloss shares
  no word with the root's;
- `MARK √ROOT «gloss» [id] → (intermediate words) → MARK WORD «gloss» [id]` — the word's gloss shares a word with
  the root's, but mostly differs.
Read the whole file. Pick the lines where the meaning moved far from the root in a surprising way, with a bridge
between the senses a reader would enjoy (tool from “make” is not surprising; “neck” from “pass across” is). Skip
plain derivatives, refinements, grammatical words, affixes and unclear glosses.

Write a JSON array to /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/out/shifts.json, each element:
{"kind": "shift", "ids": ["<root page id>", ..., "<word page id>"],
 "ru": "<one sentence in natural literary Russian: what the word means and the bridge from the root>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; forms in Latin letters with the markers Q., S., ᴹQ., N., G., ᴱQ., √, ᴹ√ ...
(the language codes of the first format: q → Q., mq → ᴹQ., eq → ᴱQ., s → S., n → N., g → G., p → ✶/√, mp → ᴹ✶/ᴹ√,
ep → ᴱ✶/ᴱ√). Do not invent facts beyond the line. Do not modify any other file. Reply with only the number of finds.


## Check on today's graph

These lines are what the same cut gives on Quettamin's graph of today but did not give on the graph the list was
first made from (pages added, links changed). Read every line to the end of the file. The list itself is
/home/claude/quettamin/studies/metaphor-stages/00-list/../../../app/graph_unexpected.json — do not propose what it already says (search the page ids
there), nor the earlier finds listed in /home/claude/quettamin/studies/metaphor-stages/00-list/08-recheck/prev_finds.json (id sets). Page ids must be from the
lines. This overrides the expected count above: expect perhaps 0–30 finds.
