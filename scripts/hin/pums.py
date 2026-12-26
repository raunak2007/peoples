import json
from collections import defaultdict
O=['Gujarati','Punjabi','Telugu','Tamil','Malayalam','Kannada','Marathi','Bengali','Hindi','Urdu']
LN={'1350':'Hindi','1360':'Urdu','1380':'Bengali','1420':'Punjabi','1440':'Marathi','1450':'Gujarati','1730':'Telugu','1737':'Kannada','1750':'Malayalam','1765':'Tamil'}
FP=dict(nj='34',ny='36',tx='48',ca='06',pa='42',il='17',ga='13',wa='53',va='51',ma='25',nc='37',mi='26')
FN=dict(nj='NewJersey',ny='NewYork',tx='Texas',ca='California',pa='Pennsylvania',il='Illinois',ga='Georgia',wa='Washington',va='Virginia',ma='Massachusetts',nc='NorthCarolina',mi='Michigan')
import csv; from collections import Counter
pc=defaultdict(Counter); nm=json.load(open('../reddy/den.json'))['name']
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
R=defaultdict(lambda:[0.]*10); H=defaultdict(set); fo=defaultdict(float)
for s,fp in FP.items():
    d=json.load(open(f'../ind/{s}.json')); ix={k:i for i,k in enumerate(d['c'])}
    for r in d['r']:
        g=lambda k:r[ix[k]].lstrip('0')
        l=LN.get(g('LANP'))
        if not l or not(g('RAC2P19')=='38' or g('RAC2P23')=='4015' or g('POBP')=='210') or g('POBP') in('231','202','229','508','368'): continue
        c,k=pc[fp+r[ix['PUMA']].zfill(5)].most_common(1)[0]
        if k/sum(pc[fp+r[ix['PUMA']].zfill(5)].values())<.6: continue
        key=nm[c].replace(' County','').replace(' city','').replace(' ','')+'/'+FN[s]; w=float(r[ix['PWGTP']] or 0); R[key][O.index(l)]+=w; H[key].add(r[ix['SERIALNO']])
json.dump({k:[len(H[k]),v] for k,v in R.items()},open('pums.json','w'))
