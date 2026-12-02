# Task: words of different origin that came to look and mean alike

/home/claude/quettamin/studies/metaphor-stages/00-list/10-check/batches/converge.txt has pairs of words alike in form and meaning but with no common source on the graph:
`C3 0.80 lang. form «gloss» [roots] ~ lang. form «gloss» [roots] [shared words] [id] [id]` or
`MARK form «gloss» [id] roots  ~  form «gloss» [id] roots`. Read the whole file. Pick only the pairs where two
words of different roots converging in form and sense is striking (light and jewel, not a word and its spelling
variant, not the same word in two conceptions). Kind "converge"; a pair whose meanings contrast instead is kind
"homophone".

Write a JSON array to /home/claude/quettamin/studies/metaphor-stages/00-list/10-check/out/converge.json, each element:
{"kind": "converge" or "homophone", "ids": ["<page id>", "<page id>"],
 "ru": "<one sentence in natural literary Russian>", "en": "<the same in English>"}
Russian glosses in «», English in “”; forms with markers Q., S., ᴹQ., N., G., ᴱQ. (codes q, s, mq, n, g, eq).
Do not invent facts beyond the line. Do not modify any other file. Reply with only the number of finds.


## Check on today's graph

These lines are what the same cut gives on Quettamin's graph of today but did not give on the graph the list was
first made from (pages added, links changed). Read every line to the end of the file. The list itself is
/home/claude/quettamin/studies/metaphor-stages/00-list/../../../app/graph_unexpected.json — do not propose what it already says (search the page ids
there), nor the earlier finds listed in /home/claude/quettamin/studies/metaphor-stages/00-list/08-recheck/prev_finds.json (id sets). Page ids must be from the
lines. This overrides the expected count above: expect perhaps 0–30 finds.
