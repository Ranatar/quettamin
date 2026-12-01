"""Valid values of scheme v2 (SCHEME.md in 01-sample)."""
LEAP = {'0', '1', '2', '3', 'e'}
MECH = {'id', 'feat', 'mtn', 'mph-s', 'mph-q', 'mph-f', 'img', 'gen', 'spec', 'neg', 'snd'}
GROUPS = set('PW MK AN BP FD CA DF AV PA MO PT SR QN TM SP EM MT LM SO WH LJ RB GR'.split()) | {'-'}
