import pandas as pd,numpy as np,glob,json,csv,time,os
from collections import defaultdict
while not(os.path.exists('i18.dat') and os.path.getsize('i18.dat')>300000): time.sleep(2)
time.sleep(3)
P=json.load(open('pu.json'))
d=pd.concat([pd.read_pickle(f) for f in glob.glob('../inc/al/*.pkl')],ignore_index=True); d=d[(d.RAC2P19==38)|(d.RAC2P24==4015)].copy(); d['p']=(d.WGTP*d.NP).astype(float)
G={'Telugu':1730,'Gujarati':1450,'Punjabi':1420,'Tamil':1765,'Hindi':1350,'Malayalam':1750,'Marathi':1440,'Kannada':1737,'W Bengali':1380,'Urdu':1360}
n=d.groupby('k').size(); T=d.groupby('k').p.sum(); Q={}
for g,c in G.items(): Q[g]=d[d.LANP==c].groupby('k').p.sum().reindex(T.index).fillna(0)/T; print(g,round(100*d[d.LANP==c].p.sum()/d.p.sum(),1),end=' ')
Q=pd.DataFrame(Q); neff=T**2/d.assign(q=d.p**2).groupby('k').q.sum()/1.3
g0=pd.Series({g:d[d.LANP==c].p.sum()/d.p.sum() for g,c in G.items()})
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); t2p={a+b+c:int(a+p) for a,b,c,p in R}
TC={}
for l in open('b18.dat'):
    p=l.rstrip().split('|')
    if p[0]=='GEO_ID': h=p.index('B02018_E021')
    elif p[0][:9]=='1400000US':
        try: TC[p[0][9:]]=float(p[h])
        except: pass
W=defaultdict(lambda:defaultdict(float)); R=csv.reader(open('zt.txt',encoding='utf-8-sig'),delimiter='|'); next(R)
for z,t,tl,al in R:
    if z and t in t2p: W[z][t2p[t]]+=(TC.get(t,0)+.01)*float(al or 0)/max(float(tl or 1),1)
L=[l.rstrip().split('|') for l in open('i18.dat')]; print('\n',L[0]); rows=[]
for a,e,m in L[1:]:
    try: e,m=float(e),float(m)
    except: continue
    w=pd.Series(W.get(a[-5:],{})); w=w[w.index.isin(T.index)] if len(w) else w
    if e<800 or not len(w): continue
    w/=w.sum(); s=(Q.loc[w.index].mul(w,axis=0)).sum(); ne=1/((w**2)/neff[w.index]).sum(); k=w.idxmax()
    rows.append((a[-5:],e,m,s,ne,P.get(str(k).zfill(7),['?'])[0]))
print(len(rows)); 
for g in G:
    print('\n',g)
    for r in sorted(rows,key=lambda r:-r[1]*r[3][g])[:7]: s=r[3][g]; sd=1.645*np.sqrt(s*(1-s)/r[4]); est=r[1]*s; e=est*np.sqrt((r[2]/r[1])**2+(sd/s)**2); print('  ',r[0],f'ind {r[1]:.0f}±{r[2]:.0f} est {est:.0f}±{e:.0f} {100*s:.0f}%±{100*sd:.0f} neff {r[4]:.0f}',r[5][:75])
print(sorted([(r[0],int(r[1])) for r in rows],key=lambda t:-t[1])[:12])
