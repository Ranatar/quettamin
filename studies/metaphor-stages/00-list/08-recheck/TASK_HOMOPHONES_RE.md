# Task (second look): near-homophones with contrasting meanings

/home/claude/ux_notes/homophones_re.txt has one pair per line: two words of the same language whose forms differ at
most in vowels at the end (or only in accents), from different roots, with nothing in common in their glosses:
`LANG. form «gloss» [page id] √ROOTS  ~  form «gloss» [page id] √ROOTS`. Read the whole file (about 1220 lines;
use the Read tool with offset/limit, about 300 lines at a time, to the end).

Most pairs are plain homonyms of no interest (lin- “sing” ~ linya “pool”). Pick only the pairs whose meanings
stand in a striking relation: opposites (ᴹQ. lin- “to sing” ~ lína- “to be silent”), a near-pun or ironic
contrast (light ~ dark, life ~ death, friend ~ foe, high ~ low, give ~ take), or a relation a reader would
enjoy noticing (a word and its own counterpart in another sphere). Expect perhaps 20–60 finds. If a word occurs
in several pairs, keep the best pair only.

Write a JSON array to /home/claude/ux_notes/out_homophones_re.json, each element:
{"kind": "homophone", "ids": ["<page id>", "<page id>"],
 "ru": "<one sentence in natural literary Russian, e.g. «Петь и молчать звучат почти одинаково: ᴹQ. lin- «петь»
        от ᴹ√LIN² и lína- «молчать» от ᴹ√DIN.»>",
 "en": "<the same in English, e.g. “To sing and to be silent sound almost alike: ᴹQ. lin- ‘to sing’ from ᴹ√LIN² and
        lína- ‘to be silent’ from ᴹ√DIN.”>"}
Russian glosses in «», English in “” or ‘’; forms of words in Latin letters as in the file; roots with √ and the
marker of their conception where the word has one (ᴹ√ for ᴹQ./N., ᴱ√ for ᴱQ./G., √ for Q./S.). Use only the page
ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply with only the number
of finds.

This is a second look: an earlier pass picked about 40 pairs and missed some good ones, e.g. Q. lúmë¹ “time, hour”
~ lúmë² “darkness” (one word for time and darkness). Look again at every line with fresh eyes, especially for exact
homonyms (equal forms, often with ¹ ²) whose meanings make a striking pair, and for opposites. Do not pick a pair
whose two words are both already in /home/claude/quettamar/data/unexpected.json as a homophone entry (search the
page ids there). Expect perhaps 10–40 finds.
