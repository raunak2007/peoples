import json,numpy as np,re
from collections import defaultdict,Counter
nm={f['attributes']['PUMA']:f['attributes']['BASENAME'] for f in json.load(open('pu.json'))['features']}
d=json.load(open('ca.json')); c=d['c']; ix={k:i for i,k in enumerate(c)}; w0=ix['PWGTP']
LN={'1350':'Hindi','1360':'Urdu','1380':'Bengali','1420':'Punjabi','1440':'Marathi','1450':'Gujarati','1730':'Telugu','1737':'Kannada','1750':'Malayalam','1765':'Tamil'}; O=['Gujarati','Punjabi','Telugu','Tamil','Malayalam','Kannada','Marathi','Bengali','Hindi','Urdu']
T=defaultdict(lambda:np.zeros((len(O),81))); n=Counter(); hh=defaultdict(set)
for r in d['r']:
    l=LN.get(r[ix['LANP']].lstrip('0')); 
    if not l or r[ix['PUMA']].zfill(5) not in nm: continue
    if not(r[ix['RAC2P19']].lstrip('0')=='38' or r[ix['RAC2P23']].lstrip('0')=='4015' or r[ix['POBP']].lstrip('0')=='210'): continue
    if r[ix['POBP']].lstrip('0') in('231','202','229','508'): continue
    w=np.array([float(x or 0) for x in r[w0:w0+81]]); N=nm[r[ix['PUMA']].zfill(5)]
    for k in (N,'~'+N.split(' County')[0]): T[k][O.index(l)]+=w; n[k]+=1; hh[k].add(r[ix['SERIALNO']])
print('hdr',[o[:5] for o in O])
for k in sorted(T):
    if not re.search('Santa Clara|Alameda|Los Angeles|Contra Costa|San Mateo|San Francisco|San Joaquin|Orange|Solano',k) or len(hh[k])<30: continue
    t=T[k]; s=100*t/t.sum(0); se=(4/80*((s[:,1:]-s[:,:1])**2).sum(1))**.5
    print(f'{k[:88]:<88} hh{len(hh[k]):>4} {t[:,0].sum():>7.0f}',' '.join(f'{a:.0f}±{1.645*b:.0f}' for a,b in zip(s[:,0],se)))
json.dump({k:[len(hh[k]),v.tolist()] for k,v in T.items()},open('t.json','w'))
