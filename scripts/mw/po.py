import zipfile,csv
from dbf import rd
t=n=0;L=[]
for x in rd('dl/b308.dbf',lambda x:x['SAC1'][:3] in('919','920','921') and x['STATEFP']=='06',['STATEFP','SAC1','P0330020','P0340020']): L.append((int(x['P0330020'])+int(x['P0340020']),x['SAC1']))
from collections import Counter
c=Counter()
for v,z in L: c[z]+=v
print('1990 county',sum(c.values()),c.most_common(8))
z=zipfile.ZipFile('dl/geo.zip'); G={}
for l in z.open(z.namelist()[0]):
    l=l.decode('latin1')
    if l[11:13]!='00': continue
    if l[8:11]=='140' and l[31:34]=='073': G[l[18:25]]=l[55:61]
    if l[8:11]=='871' and l[160:163] in('919','920','921'): G[l[18:25]]='Z'+l[160:165]
    if l[8:11]=='050' and l[31:34]=='073': G[l[18:25]]='COUNTY'
o={}
Z=lambda i:zipfile.ZipFile(f'dl/s{i:02d}.zip')
for i in(22,2):
    q=Z(i)
    for l in q.open(q.namelist()[0]):
        r=l.decode().split(',')
        if r[4] in G: o.setdefault(G[r[4]],[]).extend([float(r[5+60]),float(r[114+16])] if i==22 else [float(r[171])])
print('2000 [port,bornPortugal,pop] county',o['COUNTY']); S=lambda f,k:sorted(((v[k],n,v) for n,v in o.items() if f(n) and v[2]>500),reverse=True)[:9]
print('tracts',S(lambda n:n[0]=='0' ,0)); print('born',S(lambda n:n[0]=='0',1)[:6]); print('zip',S(lambda n:n[0]=='Z',0))
def dat(t,cols):
    r=csv.reader(open(f'dl/{t}.dat'),delimiter='|'); h=next(r); j=[h.index(c) for c in cols]; return {a[0]:[int(float(a[x] or 0)) for x in j] for a in r}
A=dat('b04006',['B04006_E062','B04006_M062','B04006_E001']); B=dat('b05006',['B05006_E024','B05006_M024','B05006_E025'])
print('2024 county',A['0500000US06073'],B['0500000US06073'])
for p in('860Z','1400'): print(p,[(k[-6:],A[k],B.get(k)) for k in sorted(A,key=lambda k:-A[k][0]) if k.startswith(p)][:11]); print(' born',[(k[-6:],B[k]) for k in sorted(B,key=lambda k:-B[k][0]) if k.startswith(p)][:6])
for t in('006900','007100','007200','007302','007303','007304','007401','007402','021402','006801','006802'): k='1400000US06073'+t; print(t,A.get(k),B.get(k))
