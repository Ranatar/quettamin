# Task: find unexpected etymologies in Eldamo notes

You read a chunk of Eldamo word entries (JSON lines: id, lang, form, gloss, speech, listed, notes) and pick
entries whose notes reveal an **unexpected etymology**: a word whose origin or literal sense is surprising,
vivid or explained by Tolkien (or by Paul Strack, Eldamo's author, for Neo-Eldarin words). Kinds:

- `shift` — the meaning moved far from the root or source word: Q. laman "animal" < √LAM "inarticulate
  sound"; Q. lango "neck" < √LAƷ "cross, pass over" (a passage, isthmus, then neck); S. rath "street" < √RATH
  "climb". The bridge between the meanings must be non-obvious. NOT: tool from "make", food from "eat",
  "to heal" → "healer", causatives "make X", plain derivatives with the same meaning.
- `named` — a word or name whose literal meaning is a picture: N. gilhof "dew", lit. "star-juice";
  Q. formen "north" = "right-hand way" (named facing west); Q. Atan "Man" = "the Second". NOT plain
  descriptive names (Q. Ondonórë "Stone Land") or transparent compounds (sun-day, mid-day).
- `converge` — two words alike in form and meaning but of different origin, or a folk etymology / reshaping
  noted in the notes (one word reshaped by association with another: Q. niquessë "frost-pattern" reshaped by
  association with quessë "feather").
- `check` — the notes say a link is doubtful, or the derivation Eldamo gives looks like a merge of two roots.

Quality over quantity: in a chunk of ~470 entries expect perhaps 10–40 real finds. Skip entries with
`"listed": true` unless the notes add a clearly different etymology (they are already in the list). Prefer
Tolkien's own words; Neo-Eldarin coinages are fine when the picture is striking.

For each find, look up the Eldamo page ids of the words and roots involved:
`python3 /home/claude/tools/lookup.py 'lang|form' ...` (lang empty to search all languages; roots have lang
p, mp, ep or np and capital forms like LAM, (A)LAK). Put the root first for a shift. Use only ids the lookup
finds.

Write the result as a JSON array to the output file named in your instructions, each element:
{"kind": "shift|named|converge|check", "ids": ["<page id>", ...],
 "ru": "<one or two sentences in natural literary Russian: what the word is and the bridge of meaning; cite
        the source in parentheses if the notes give one, e.g. (PE17/91)>",
 "en": "<the same in English>",
 "evidence": "<a short quote from the notes that supports it>"}
Style of ru/en like: "Шея — от «пересекать, проходить»: праформа ✶langō значила проход, перевал, перешеек и лишь
потом шею (PE17/91–92)." / "The neck from “cross, pass over”: ✶langō first meant a passage, a mountain pass or
isthmus, then the neck (PE17/91–92)." Russian glosses in «», English in “”. Forms of words in Latin letters.
Do not invent facts beyond the notes. Do not modify any file except your output file. Reply at the end with
only the number of finds and the output path.


## Second look

This is a second look: a first pass over these candidates picked some and missed good ones (for instance a
pair of near-homophones Q. lúmë “time” ~ lúmë “darkness” went unnoticed). The candidates already in the list are
removed from the input. Read every line again with fresh eyes, to the end of the file. Do not re-propose earlier
finds: /home/claude/ux_notes/prev_finds.json is a list of the id sets of all earlier finds (picked or rejected);
skip a find whose set of ids equals one of them. This instruction overrides the expected count above: expect
perhaps 5–30 finds.
