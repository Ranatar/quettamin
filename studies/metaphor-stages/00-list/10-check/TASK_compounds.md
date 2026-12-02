# Task: compounds whose literal meaning is a picture

/home/claude/quettamin/studies/metaphor-stages/00-list/10-check/batches/compounds.txt has one compound per line:
`[page id] LANG. form «gloss» = LANG. element «gloss» [page id] + LANG. element «gloss» [page id] ...`
(roots of elements are shown as capital forms; "(notes)" means Eldamo has notes on the word, not shown here).
Each line is a compound whose gloss shares no word with the glosses of its elements, so its literal meaning
differs from what it means. Read the whole file (about 2540 lines; use the Read tool with offset/limit, about
300 lines at a time, to the end).

Pick the compounds whose literal meaning is a vivid or surprising picture — a kenning, a metaphor, a calque
with a striking image: "dandelion = day + eye", "dew = star + juice", "whale = wave + sheep",
"schadenfreude = wound + joy", "mushroom = fairy + canopy". Skip:
- transparent or merely descriptive compounds (Ondonórë "Gondor" = stone + land; "noon" = mid + day;
  "high king"; place names that just say "X of Y");
- compounds whose literal sense is just the gloss in other words (synonym glosses: "flood" = "great water");
- lines where an element gloss is "?" so the literal sense cannot be read;
- most names of persons and places, unless the literal meaning is truly striking.
Quality over quantity: expect perhaps 60–150 finds. Neo-Eldarin coinages (ᴺQ., ᴺS.) are welcome when the
picture is striking, but prefer Tolkien's words when two say the same.

Write a JSON array to /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/out/compounds.json, each element:
{"kind": "named", "ids": ["<compound page id>", "<element page id>", ...],
 "ru": "<one sentence in natural literary Russian: what the word means and its literal picture, e.g.
        «Одуванчик — «око дня»: glonthen = glôn «дня» + hen «глаз».»>",
 "en": "<the same in English, e.g. “The dandelion is the ‘eye of day’: glonthen = glôn ‘of day’ + hen ‘eye’.”>"}
Russian glosses in «», English in “”; forms of words in Latin letters, as in the file. Use only the page ids
given in the line. Do not invent facts beyond the line. Do not modify any other file. Reply at the end with
only the number of finds.


## Check on today's graph

These lines are what the same cut gives on Quettamin's graph of today but did not give on the graph the list was
first made from (pages added, links changed). Read every line to the end of the file. The list itself is
/home/claude/quettamin/studies/metaphor-stages/00-list/../../../app/graph_unexpected.json — do not propose what it already says (search the page ids
there), nor the earlier finds listed in /home/claude/quettamin/studies/metaphor-stages/00-list/08-recheck/prev_finds.json (id sets). Page ids must be from the
lines. This overrides the expected count above: expect perhaps 0–30 finds.
