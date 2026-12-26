import csv,json,numpy as np
from collections import defaultdict
s=open('sp2.py').read().split("g=np.random")[0]
import io,contextlib
# area shares per PUMA
import re
P=json.load(open('pu.json')); c=lambda pre:[k for k in P if re.match(pre,k)]
A=open('a.py').read().split("A='''")[1].split("'''")[0].split('\n'); NN=s.split("NN='''")[1].split("'''")[0].split('\n')
AR=[l for l in A if l[:7] not in('Queens|','Brookly')]+NN; sh={}
for l in AR:
    n,p,x,m=l.split('|'); ks=[k for k in P if k[:5]=='06085' and k!='0608507'] if p=='SCC' else {k for q in p.split() for k in c(q+'$')}
    x=np.array(x.split(),float)
    for k in ks: sh[k]=(n,x/x.sum())
O={}
def setx(ks,n,x):
    x=np.array(x.split(),float)
    for k in ks: sh[k]=(n,x/x.sum())
exec(open('ov.py').read())
t2p={r['STATEFP']+r['COUNTYFP']+r['TRACTCE']:r['STATEFP']+r['PUMA5CE'] for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig'))}
TC={}
for l in open('b18.dat'):
    p=l.rstrip().split('|')
    if p[0][:9]=='1400000US':
        try: TC[p[0][9:]]=float(p[HB])
        except: pass
    elif 'GEO_ID'==p[0]: HB=p.index('B02018_E002')
Zp=defaultdict(lambda:defaultdict(float)); R=csv.reader(open('zt.txt',encoding='utf-8-sig'),delimiter='|'); h=next(R)
for z,t,tl,al in R:
    if z and t in t2p: Zp[z][t2p[t]]+=(TC.get(t,0)+.01)*float(al or 0)/max(float(tl or 1),1)
out=[];un=[]
H=None
for l in open('z18.dat'):
    p=l.rstrip('\n').split('|')
    if H is None: H=p; e,m=H.index('B02018_E002'),H.index('B02018_M002'); continue
    try: cn,mo=float(p[e]),float(p[m])
    except: continue
    z=p[0][-5:]; w=Zp.get(z,{}); W=sum(w.values())
    if cn<2500 or not W: continue
    v=np.zeros(5);cov=0;nm={}
    for k,a in w.items():
        if k in sh: v+=a/W*sh[k][1];cov+=a/W; nm[sh[k][0]]=a/W
    (out if cov>.6 else un).append((z,cn,mo,v/max(cov,1e-9),max(nm,key=nm.get) if nm else P.get(max(w,key=w.get),['?'])[0]))
print(len(out),len(un)); print('uncovered',[(u[0],int(u[1]),u[4][:45]) for u in sorted(un,key=lambda u:-u[1])[:12]])
for i,o in enumerate(['GD/HK','Fujian','Shanghai','North','Inland']):
    print('\n',o)
    for r in sorted(out,key=lambda r:-r[1]*r[3][i])[:9]: print('  ',r[0],r[4],f'cn {r[1]:.0f}±{r[2]:.0f} est {r[1]*r[3][i]:.0f} ({100*r[3][i]:.0f}%)')
print('biggest',[(r[0],int(r[1])) for r in sorted(out,key=lambda r:-r[1])[:20]])
