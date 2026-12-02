# Task: compounds whose literal meaning is a picture

/home/claude/ux_notes/re_compounds2b.txt has one compound per line:
`[page id] LANG. form «gloss» = LANG. element «gloss» [page id] + LANG. element «gloss» [page id] ...`
(roots of elements are shown as capital forms; "(notes)" means Eldamo has notes on the word, not shown here).
In each line the gloss of the compound SHARES some word with the glosses of its elements, but most of it is
different: the literal sense may still be a striking picture (one element named in the gloss, the other a
metaphor), or the shared word is a coincidence. Most lines are transparent; pick only real pictures. Read the whole file (about 1150 lines; use the Read tool with offset/limit, about
300 lines at a time, to the end).

Pick the compounds whose literal meaning is a vivid or surprising picture — a kenning, a metaphor, a calque
with a striking image: "dandelion = day + eye", "dew = star + juice", "whale = wave + sheep",
"schadenfreude = wound + joy", "mushroom = fairy + canopy". Skip:
- transparent or merely descriptive compounds (Ondonórë "Gondor" = stone + land; "noon" = mid + day;
  "high king"; place names that just say "X of Y");
- compounds whose literal sense is just the gloss in other words (synonym glosses: "flood" = "great water");
- lines where an element gloss is "?" so the literal sense cannot be read;
- most names of persons and places, unless the literal meaning is truly striking.
Quality over quantity: expect perhaps 10–50 finds. Neo-Eldarin coinages (ᴺQ., ᴺS.) are welcome when the
picture is striking, but prefer Tolkien's words when two say the same.

Write a JSON array to /home/claude/ux_notes/out_re_compounds2b.json, each element:
{"kind": "named", "ids": ["<compound page id>", "<element page id>", ...],
 "ru": "<one sentence in natural literary Russian: what the word means and its literal picture, e.g.
        «Одуванчик — «око дня»: glonthen = glôn «дня» + hen «глаз».»>",
 "en": "<the same in English, e.g. “The dandelion is the ‘eye of day’: glonthen = glôn ‘of day’ + hen ‘eye’.”>"}
Russian glosses in «», English in “”; forms of words in Latin letters, as in the file. Use only the page ids
given in the line. Do not invent facts beyond the line. Do not modify any other file. Reply at the end with
only the number of finds.


## Second look

This is a second look: a first pass over these candidates picked some and missed good ones (for instance a
pair of near-homophones Q. lúmë “time” ~ lúmë “darkness” went unnoticed). The candidates already in the list are
removed from the input. Read every line again with fresh eyes, to the end of the file. Do not re-propose earlier
finds: /home/claude/ux_notes/prev_finds.json is a list of the id sets of all earlier finds (picked or rejected);
skip a find whose set of ids equals one of them. This instruction overrides the expected count above: expect
perhaps 5–30 finds.
