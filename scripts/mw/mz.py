import csv
from collections import Counter
from dbf import rd
c9=Counter();p9=Counter()
for x in rd('dl/b301.dbf',lambda x:x['SAC1'][:3] in('919','920','921') and x['STATEFP']=='06',['STATEFP','SAC1','P0110002','P0010001']): c9[x['SAC1']]+=int(x['P0110002']); p9[x['SAC1']]+=int(x['P0010001'])
s=open('dl/b80.txt','rb').read().decode('latin1'); m8={}
for i in range(0,len(s),12096):
    r=s[i:i+12096]
    if r[9:11]=='35' and r[82:85] in('919','920','921'): v=[int(r[576+9*j:585+9*j]) for j in range(6)]; m8[r[82:87]]=(v[1],sum(v))
def dat(t,cols):
    r=csv.reader(open(f'dl/{t}.dat'),delimiter='|'); h=next(r); j=[h.index(c) for c in cols]; return {a[0]:[int(float(a[x] or 0)) for x in j] for a in r}
A=dat('b03001',['B03001_E004','B03001_E001','B03001_M004']); B=dat('b05006',['B05006_E160','B05006_M160'])
print('county 80',sum(v[0] for v in m8.values()),sum(v[1] for v in m8.values()),'90',sum(c9.values()),sum(p9.values()),'24',A['0500000US06073'],B['0500000US06073'])
f=lambda a,b:f'{100*a/b:.0f}%' if b else '-'
for k in sorted((k for k in A if '860Z' in k and A[k][1]>3000),key=lambda k:-A[k][0]/A[k][1])[:24]:
    z=k[-5:]; print(z,'24',f(*A[k][:2]),A[k][0],'MXborn/Mex',f(B[k][0],A[k][0]),'| 90',f(c9[z],p9[z]),c9[z],'| 80',f(*m8[z]) if z in m8 else '-',m8.get(z))
