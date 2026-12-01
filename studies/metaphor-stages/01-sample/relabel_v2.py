"""Bring the first annotation (01-sample/data/ann.tsv, scheme v1) to scheme v2 (SCHEME.md): every change is listed here with the rule that makes it."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
from pathlib import Path
DATA = SAMPLE_DATA
# card: (leap, mech, par, rule)
CHANGES = {
    'C009': ('1', 'mtn', 'n', 'R2: shaped stone is the result of pounding, the link is plain'),
    'C014': ('0', 'id', '-', 'R2: action noun of beget'),
    'C027': ('0', 'id', '-', 'R3: widening inside one kind (ether, heaven)'),
    'C028': ('0', 'id', '-', 'R3: cry > voice inside one kind'),
    'C029': ('0', 'id', '-', 'R2: place noun of sit, throne is a narrowing of seat'),
    'C039': ('1', 'img', 'n', 'R8: again-twilight, image compound, the link is plain'),
    'C054': ('0', 'id', '-', 'R4: regular adjective of the sibling iron'),
    'C067': ('1', 'gen', 'n', 'R4: judged from the sibling out of, forth'),
    'C084': ('0', 'id', '-', 'R4: regular agent noun of the sibling sheep'),
    'C096': ('1', 'feat', 'y', 'R5: the valley named by its place between'),
    'C099': ('1', 'img', 'y', 'R8: through-sight, cf. English insight'),
    'C118': ('0', 'id', '-', 'R2: result and place noun of dig'),
    'C131': ('0', 'id', '-', 'R4: feminine of the sibling lord'),
    'C135': ('0', 'id', '-', 'R1: the root gloss already holds command, rule'),
    'C157': ('0', 'id', '-', 'R4: feminine of the sibling lion'),
    'C162': ('0', 'id', '-', 'R4: regular adjective of the sibling circle'),
    'C171': ('0', 'id', '-', 'R3: wash > splash inside one kind'),
    'C221': ('0', 'id', '-', 'R2: result noun of cut'),
    'C240': ('1', 'img', 'y', 'R8: one who stands by, cf. English stand by'),
    'C274': ('0', 'id', '-', 'R3: time > month inside one kind'),
    'C279': ('0', 'id', '-', 'R1: the gloss holds narrow'),
    'C286': ('0', 'id', '-', 'R1: the gloss holds enclosure'),
    'C294': ('0', 'id', '-', 'R2, R4: agent of construct (sibling), narrowed'),
    'C327': ('0', 'id', '-', 'R4: result noun of the sibling devour, destroy'),
    'C354': ('0', 'id', '-', 'R3: blow > air inside one kind'),
    'C363': ('0', 'id', '-', 'R3: branch > plant inside one kind'),
    'C368': ('0', 'id', '-', 'R4: action noun of the sibling drag, draw'),
    'C376': ('0', 'id', '-', 'R1: the root gloss holds fringe'),
    'C377': ('0', 'id', '-', 'R1: the root gloss holds feel'),
    'C396': ('0', 'id', '-', 'R1: the root gloss holds noble'),
    'C414': ('0', 'id', '-', 'R4: feminine of the sibling king'),
    'C425': ('0', 'id', '-', 'R8: un-say, a literal compound'),
    'C430': ('1', 'mtn', 'y', 'R6: named by its habitat, cf. water lily'),
    'C488': ('0', 'id', '-', 'R3: circle, orb > orb of the Moon inside one kind'),
    'C503': ('0', 'id', '-', 'R2: result noun of cook'),
    'C533': ('1', 'img', 'y', 'R8: say-out, cf. Latin renuntiare'),
    # after the test of two fresh agents (agree_v2.py): five cards where both were right against the reference,
    # and the clarified e rule (judge from the nearest member of a mixed nest)
    'C138': ('1', 'mph-q', 'y', 'R1: strange is a figurative addition to other, cf. Latin alienus'),
    'C323': ('1', 'mtn', 'y', 'R9: a day named by its deity, cf. Thursday'),
    'C403': ('1', 'mtn', 'y', 'R6: a place named by its material, cf. Russian пески'),
    'C491': ('1', 'feat', 'y', 'R9: a man named by an attribute, as Longbeard'),
    'C529': ('1', 'feat', 'y', 'R5: a valley named as the place going down'),
    'C128': ('0', 'id', '-', 'R4: judged from the nest member chill, cold'),
    'C097': ('1', 'mtn', 'y', 'R4: greeting from the nest member blessing, cf. Latin salve'),
    'C182': ('0', 'id', '-', 'R4: town from the nest member house, dwelling'),
    'C343': ('1', 'mtn', 'n', 'R4: gates of the Sun from the nest member sunrise, east'),
    'C305': ('2', 'mtn', 'n', 'mech 3: a quality named by its typical bearer'),
}
# domains for cards that had none in v1 (they were x there)
DOMAINS = {'C097': ('RB', 'LM'), 'C182': ('DF', 'DF'), 'C343': ('PW', 'DF')}
if __name__ == '__main__':
    out = []
    for l in open(DATA / 'ann.tsv'):
        f = l.rstrip('\n').split('\t')
        if f[1] == 'x': f[1] = 'e'
        if f[0] in CHANGES:
            leap, mech, par, _ = CHANGES[f[0]]
            f[1], f[2], f[5] = leap, mech, par
        if f[0] in DOMAINS:
            f[3], f[4] = DOMAINS[f[0]]
        out.append('\t'.join(f))
    open(DATA / 'ann_v2.tsv', 'w').write('\n'.join(out) + '\n')
    print(len(out), 'rows,', len(CHANGES), 'changed')
