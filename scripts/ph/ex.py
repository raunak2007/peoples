import sys,zipfile,io,json,re
from collections import Counter
fn=sys.argv[1]; s=fn[-6:-4]; z=zipfile.ZipFile(fn); n=[x for x in z.namelist() if x.endswith('.csv')][0]
f=io.TextIOWrapper(z.open(n),encoding='latin1'); h=next(f).rstrip('\n').replace('"','').split(',')
C=['PUMA','PWGTP','POBP','LANP','RAC1P','RACAIAN','HISP','YOEP','SCHL','AGEP','STATE' if 'STATE' in h else 'ST','RACFIL' if 'RACFIL' in h else 'RAC2P']
C=[c if c in h else {'RAC2P':'RAC2P23' if 'RAC2P23' in h else 'RAC2P19'}.get(c,c) for c in C]
I=[h.index(c) for c in C]; mx=max(I)+1; P=re.compile(r',"?0?303"?,|,"?(?:2910|2920|2950|3150|3190)"?,'); M=[];F=[]
for l in f:
    if not P.search(l): continue
    r=l.split(',',mx); v=[r[i].strip('"\n') for i in I]
    if v[2].lstrip('0')=='303': M.append(v)
    if v[3].lstrip('0') in('2910','2920','2950','3150','3190'): F.append(v)
json.dump({'cols':C,'M':M,'F':F},open(f'x_{s}.json','w')); print(s,C[-1],len(M),len(F),flush=True)
