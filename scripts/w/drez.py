import zipfile,csv,io,json,sys
from collections import Counter,defaultdict
z=zipfile.ZipFile(sys.argv[1]); r=csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding='latin-1')); F=r.fieldnames; print(F)
g=lambda k:[f for f in F if k in f.lower()][0]; ln,zp,ty=g('last'),g('zip'),g('type'); C=defaultdict(Counter)
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
for x in r:
    if 'corp' in (x[ty] or '').lower(): continue
    s=(x[ln] or '').upper().strip().split(' ')[0].split(',')[0]
    if s in S: C[(x[zp] or '')[:5]][s]+=1
json.dump(C,open(sys.argv[2],'w')); print(sum(sum(c.values()) for c in C.values()))
