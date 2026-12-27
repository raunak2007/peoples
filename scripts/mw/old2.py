import json,zipfile,csv,io,pandas as pd,numpy as np
from collections import defaultdict
from dbf import rd
o=json.load(open('seg.json')); ok=lambda z:z[:3] in('919','920','921')
# 2000
geo={}
for l in zipfile.ZipFile('dl/geo.zip').open('cageo.uf3') if 'cageo.uf3' in zipfile.ZipFile('dl/geo.zip').namelist() else zipfile.ZipFile('dl/geo.zip').open(zipfile.ZipFile('dl/geo.zip').namelist()[0]):
    l=l.decode('latin1'); s=l[8:11]
    if l[11:13]!='00': continue
    if s=='871' and ok(l[160:165]): geo[l[18:25]]=l[160:165]
    if s=='050' and l[31:34]=='073': geo[l[18:25]]='COUNTY'
    if s=='040': geo[l[18:25]]='CA'
R=defaultdict(dict)
def seg(i,want):
    z=zipfile.ZipFile(f'dl/s{i:02d}.zip')
    for l in z.open(z.namelist()[0]):
        r=l.decode().rstrip().split(',')
        if r[4] in geo:
            for n,p in want.items(): R[geo[r[4]]][n]=sum(float(r[j]) for j in p)
P=lambda g,*k:[o[g][1]+x-1 for x in k]
W={'pop':P('P021',1),'loc':P('P021',3),'mw':P('P021',6),'ne':P('P021',5),'so':P('P021',7),'we':P('P021',8),'p5':P('P024',1),'mv':P('P024',10),'mvall':P('P024',9,10,11,12),'ab':P('P021',13),'mNE':P('P024',9),'mSO':P('P024',11),'mWE':P('P024',12)}
by=defaultdict(dict)
for n in W: by[o['P024' if n in('p5','mv','mvall','mNE','mSO','mWE') else 'P021'][0]][n]=W[n]
for g,k in(('PCT018',(41,)),): by[o[g][0]]['ger']=P(g,*k); by[o[g][0]]['ita']=P(g,50)
for i,w in by.items(): seg(i,w)
d0=pd.DataFrame(R).T
# 1990
ITA=['P0330016','P0340016']; K={}
for f,c in(('09',['P042000%d'%i for i in range(1,10)]+['P04300%02d'%i for i in range(1,11)]),('08',['P0330012','P0340012']+ITA)):
    for r in rd(f'dl/b3{f}.dbf',lambda x:ok(x['SAC1']) and x['STATEFP']=='06',['SUMLEV','STATEFP','CNTY','SAC1','SAC10','LOGRECNU']+c): K.setdefault(r['LOGRECNU'],{}).update(r)
k=pd.DataFrame(K).T; print(k.groupby('SUMLEV').size(),k.SAC10.unique())
num=[c for c in k if c[0]=='P' and c[1:].isdigit()]; k[num]=k[num].apply(pd.to_numeric)
lv=k.SUMLEV.value_counts().index; q=k[k.SUMLEV==('810' if '810' in set(lv) else lv[0])].groupby('SAC1')[num].sum()
p42=q[['P042000%d'%i for i in range(1,10)]].sum(axis=1); p43=q[['P04300%02d'%i for i in range(1,11)]].sum(axis=1)
d9=pd.DataFrame({'pop':p42,'loc':q.P0420001,'mw':q.P0420003,'p5':p43,'mv':q.P0430005,'mvall':q[['P0430004','P0430005','P0430006','P0430007']].sum(axis=1),'ger':q.P0330012+q.P0340012,'ne':q.P0420002,'so':q.P0420004,'we':q.P0420005,'ab':q.P0420009,'mNE':q.P0430004,'mSO':q.P0430006,'mWE':q.P0430007,'ita':q[ITA].sum(axis=1)})
# 1980
s=open('dl/b80.txt','rb').read().decode('latin1'); L=[s[i:i+12096] for i in range(0,len(s),12096)]
import re; T=lambda r,b,n:[int(r[b-1+9*i:b+8+9*i] or 0) for i in range(n)]
x=L[5]; zp=[m.start()+1 for m in re.finditer(r'(?=9\d{4})',x[:300])]; print('sum',sorted({r[9:11] for r in L}),{r[7:9] for r in L}, zp, repr(x[:300]))
json.dump(1,open('ok','w')); d0.to_pickle('e00.pkl'); d9.to_pickle('e90.pkl')
print(d0.loc[['CA','COUNTY']].to_string()); print(len(d0),len(d9),d9.sum().to_dict())
