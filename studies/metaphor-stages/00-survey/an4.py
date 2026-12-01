import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'common'))
from paths import *
HERE = Path(__file__).resolve().parent
import pickle
from collections import Counter
rows=pickle.load(open(HERE / 'comp.pkl','rb'))
W,cats=pickle.load(open(HERE / 'W2.pkl','rb'))
MAC={'PW':'природа','AN':'природа','AV':'природа','BP':'тело','FD':'вещи','CA':'вещи','DF':'вещи','PA':'вещи','WH':'вещи',
 'MO':'пространство/время','SR':'пространство/время','QN':'пространство/время','TM':'пространство/время','SP':'чувства',
 'MK':'люди/общество','SO':'люди/общество','PT':'люди/общество','LJ':'люди/общество',
 'EM':'эмоции','MT':'ум','LM':'речь/музыка','RB':'вера','GR':'грамм'}
for st in 'EML':
    allw=[w for w in W.values() if w['st']==st and w.get('cat') in cats and not w['v'][:1].isupper()]
    base=Counter(MAC[cats[w['cat']][0]] for w in allw)
    R=[r for r in rows if r['st']==st and r['tg'] and not r['proper']]
    nc=Counter(MAC[r['tg']] for r in R if r['nc'])
    allc=Counter(MAC[r['tg']] for r in R)
    cross=Counter(MAC[r['tg']] for r in R if r['egs'] and r['tg'] not in r['egs'])
    print('==',st,'слов с cat',len(allw),'сложений',len(R))
    for m in ['природа','тело','вещи','пространство/время','чувства','люди/общество','эмоции','ум','речь/музыка','вера']:
        b=base[m]/sum(base.values()); a=allc[m]/max(sum(allc.values()),1); n=nc[m]/max(sum(nc.values()),1); x=cross[m]/max(sum(cross.values()),1)
        print(f'  {m:20} лексикон {100*b:5.1f}%  сложения {100*a:5.1f}%  несводимые {100*n:5.1f}% ({nc[m]})  межобл. {100*x:5.1f}% ({cross[m]})')
