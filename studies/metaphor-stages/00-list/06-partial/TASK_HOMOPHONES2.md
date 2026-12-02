# Task: near-homophones with contrasting meanings

/home/claude/ux_notes/homophones2.txt has one pair per line: two words of the same language whose forms differ at
most in vowels at the end (or only in accents), from different roots, whose glosses SHARE some word but
mostly differ:
`LANG. form «gloss» [page id] √ROOTS  ~  form «gloss» [page id] √ROOTS`. Read the whole file (about 64 lines;
use the Read tool with offset/limit, about 300 lines at a time, to the end).

Most pairs are plain homonyms of no interest (lin- “sing” ~ linya “pool”). Pick only the pairs whose meanings
stand in a striking relation: opposites (ᴹQ. lin- “to sing” ~ lína- “to be silent”), a near-pun or ironic
contrast (light ~ dark, life ~ death, friend ~ foe, high ~ low, give ~ take), or a relation a reader would
enjoy noticing (a word and its own counterpart in another sphere). Besides contrasts (kind "homophone"), you may pick pairs of different roots that came to look and mean nearly
alike (kind "converge") — only if striking. The file has about 64 lines; expect perhaps 3–15 finds. If a word occurs
in several pairs, keep the best pair only.

Write a JSON array to /home/claude/ux_notes/out_homophones2.json, each element:
{"kind": "homophone" or "converge", "ids": ["<page id>", "<page id>"],
 "ru": "<one sentence in natural literary Russian, e.g. «Петь и молчать звучат почти одинаково: ᴹQ. lin- «петь»
        от ᴹ√LIN² и lína- «молчать» от ᴹ√DIN.»>",
 "en": "<the same in English, e.g. “To sing and to be silent sound almost alike: ᴹQ. lin- ‘to sing’ from ᴹ√LIN² and
        lína- ‘to be silent’ from ᴹ√DIN.”>"}
Russian glosses in «», English in “” or ‘’; forms of words in Latin letters as in the file; roots with √ and the
marker of their conception where the word has one (ᴹ√ for ᴹQ./N., ᴱ√ for ᴱQ./G., √ for Q./S.). Use only the page
ids of the line. Do not invent facts beyond the line. Do not modify any other file. Reply with only the number
of finds.
