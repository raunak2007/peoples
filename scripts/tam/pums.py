import sys,zipfile,io,json
from collections import defaultdict
s=sys.argv[1]; z=zipfile.ZipFile(f'p{s}.zip'); n=[x for x in z.namelist() if x.endswith('.csv')][0]
f=io.TextIOWrapper(z.open(n),encoding='latin1'); h=next(f).rstrip('\n').split(','); I=[h.index(c) for c in('LANP','POBP','PUMA','PWGTP','STATE' if 'STATE' in h else 'ST','YOEP')]; W=[h.index(f'PWGTP{i}') for i in range(1,81)]
out=[]
for l in f:
    if '1765' not in l: continue
    r=l.rstrip('\n').split(',')
    if len(r)!=len(h): import csv; r=next(csv.reader([l]))
    if r[I[0]].strip('"').lstrip('0')=='1765': out.append([r[i].strip('"') for i in I[1:]]+[[int(r[i]) for i in W]])
json.dump(out,open(f'us_{s}.json','w')); print(s,len(out))
