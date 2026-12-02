# Task: shifts of meaning from a root, with partly shared glosses

/home/claude/ux_notes/re_shift2.txt has one derivation chain per line (about 530 lines):
`ROOT «gloss» [page id] → (intermediate words) → WORD «gloss» [page id]`. In every line the word's gloss SHARES
some word with the root's gloss, but most of it is different (at most a third of the words shared). Read the
whole file (Read tool, about 250 lines at a time, to the end).

Pick the lines where, despite the shared word, the meaning moved far from the root in a surprising way: the
word keeps a trace of the root's sense but adds an unexpected one (√NGAW “howl” → “howl; distort”), or the
shared word is used in another sense (“light” as brightness vs. weight), or the bridge between the senses is
non-obvious. Skip plain derivatives, refinements and synonyms (tool from “make”, “to heal” → “healer”,
causatives, “clumsy” → “clumsy fellow”), grammatical words and affixes, and lines whose glosses are “?” or
unclear. Expect perhaps 10–50 finds. If several lines of one root say the same, keep the best.

Write a JSON array to /home/claude/ux_notes/out_re_shift2.json, each element:
{"kind": "shift", "ids": ["<root page id>", ..., "<word page id>"] (the ids of the line, in its order),
 "ru": "<one sentence in natural literary Russian: what the word means and the bridge from the root, e.g.
        «Шея — от «пересекать, проходить»: ✶langō значило проход, перевал, перешеек и лишь потом шею.»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; forms in Latin letters with the markers of the file (Q., S., ᴹQ., N.,
ᴺQ., √, ᴹ√ ...). Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any
other file. Reply with only the number of finds.


## Second look

This is a second look: a first pass over these candidates picked some and missed good ones (for instance a
pair of near-homophones Q. lúmë “time” ~ lúmë “darkness” went unnoticed). The candidates already in the list are
removed from the input. Read every line again with fresh eyes, to the end of the file. Do not re-propose earlier
finds: /home/claude/ux_notes/prev_finds.json is a list of the id sets of all earlier finds (picked or rejected);
skip a find whose set of ids equals one of them. This instruction overrides the expected count above: expect
perhaps 5–30 finds.
