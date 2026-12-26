import zipfile,csv,io,json,sys
from collections import Counter,defaultdict
z=zipfile.ZipFile(sys.argv[1]); n=z.namelist()[0]
r=csv.DictReader(io.TextIOWrapper(z.open(n),encoding='latin-1')); print(r.fieldnames)
C=defaultdict(Counter); CT=defaultdict(Counter); seen=set(); t=0; vals=Counter()
ln=[f for f in r.fieldnames if 'last' in f.lower()][0]; co=[f for f in r.fieldnames if 'county' in f.lower()][0]; ci=[f for f in r.fieldnames if 'city' in f.lower()][0]; ty=[f for f in r.fieldnames if 'lic_type' in f.lower() or 'type' in f.lower()]
for x in r:
    t+=1
    s=(x[ln] or '').upper().strip().split(' ')[0].split(',')[0]
    for f in ty: vals[f,x[f]]+=1
    if ty and 'corp' in x[ty[0]].lower(): continue
    C[(x[co] or '').upper().strip()][s]+=1; CT[(x[ci] or '').upper().strip()][s]+=1
print(t,vals.most_common(12))
json.dump({'county':C,'city':CT},open(sys.argv[2],'w'))
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','SHEN','GU','LU','XU','ZHU','QIAN','YAO','ZHAO','MA','GUO','HAN','SUN','GAO','CHAN','WONG']
print(S)
for k in ['LOS ANGELES','ORANGE','SANTA CLARA','SAN FRANCISCO','ALAMEDA','SAN MATEO','CONTRA COSTA','SAN DIEGO','SAN BERNARDINO','SACRAMENTO','RIVERSIDE']: print(k,[C[k][s] for s in S])
for k in ['IRVINE','CUPERTINO','ARCADIA','MONTEREY PARK','SAN GABRIEL','ALHAMBRA','ROWLAND HEIGHTS','DIAMOND BAR','FREMONT','SAN JOSE','OAKLAND','PALO ALTO','SUNNYVALE','SAN MARINO','TEMPLE CITY','WALNUT']: print(k,[CT[k][s] for s in S])
