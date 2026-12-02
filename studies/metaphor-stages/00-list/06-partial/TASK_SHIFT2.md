# Task: shifts of meaning from a root, with partly shared glosses

/home/claude/ux_notes/shift2.txt has one derivation chain per line (about 530 lines):
`ROOT «gloss» [page id] → (intermediate words) → WORD «gloss» [page id]`. In every line the word's gloss SHARES
some word with the root's gloss, but most of it is different (at most a third of the words shared). Read the
whole file (Read tool, about 250 lines at a time, to the end).

Pick the lines where, despite the shared word, the meaning moved far from the root in a surprising way: the
word keeps a trace of the root's sense but adds an unexpected one (√NGAW “howl” → “howl; distort”), or the
shared word is used in another sense (“light” as brightness vs. weight), or the bridge between the senses is
non-obvious. Skip plain derivatives, refinements and synonyms (tool from “make”, “to heal” → “healer”,
causatives, “clumsy” → “clumsy fellow”), grammatical words and affixes, and lines whose glosses are “?” or
unclear. Expect perhaps 10–50 finds. If several lines of one root say the same, keep the best.

Write a JSON array to /home/claude/ux_notes/out_shift2.json, each element:
{"kind": "shift", "ids": ["<root page id>", ..., "<word page id>"] (the ids of the line, in its order),
 "ru": "<one sentence in natural literary Russian: what the word means and the bridge from the root, e.g.
        «Шея — от «пересекать, проходить»: ✶langō значило проход, перевал, перешеек и лишь потом шею.»>",
 "en": "<the same in English>"}
Russian glosses in «», English in “”; forms in Latin letters with the markers of the file (Q., S., ᴹQ., N.,
ᴺQ., √, ᴹ√ ...). Use only the page ids of the line. Do not invent facts beyond the line. Do not modify any
other file. Reply with only the number of finds.
