import pandas as pd,numpy as np,glob,csv,json,re
from collections import defaultdict,Counter
from concurrent.futures import ThreadPoolExecutor
W=['PWGTP']+[f'PWGTP{i}' for i in range(1,81)]
rd=lambda f:pd.read_csv(f,usecols=['STATE','PUMA','ESR','INDP','OCCP','POBP','LANP']+W,dtype={'PUMA':str},low_memory=False)
d=pd.concat([rd(f) for f in glob.glob('di/*.gz')],ignore_index=True); d['k']=d.STATE.astype(int).astype(str).str.zfill(2)+d.PUMA.str.zfill(5)
N=lambda c:pd.to_numeric(d[c],errors='coerce')
print('persons',len(d),d.PWGTP.sum()); d=d[N('ESR').isin([1,2])].reset_index(drop=True); o,i,la=N('OCCP').to_numpy(),N('INDP').to_numpy(),N('LANP').to_numpy()
tech=((o>=1005)&(o<=1108))|(o==110)|(o==1400); med=((o>=3000)&(o<=3655))|(o==350); tr=o==9130
gas=i==5090; conv=i==4973; mot=i==8660; rest=i==8680
C=np.select([tr,tech,med,gas,conv,mot,rest],range(7),7); NM=['truck','tech','med','gas','conv','motel','rest','other']
WM=d[W].to_numpy(float); print('employed',len(d),WM[:,0].sum())
def st(m):
    ix=np.where(m)[0]; w=WM[ix]; b=w.sum(0); r=[]
    for c in range(8):
        p=w[C[ix]==c].sum(0)/b; r.append((100*p[0],164.5*np.sqrt(4/80*((p[1:]-p[0])**2).sum()),p[0]*b[0]))
    return r,len(ix),b[0]
def show(n,m):
    r,k,b=st(m); print(n[:48].ljust(48),' '.join(f'{a}{x[0]:5.1f}±{x[1]:<4.1f}' for a,x in zip(['Tr','Te','Me','Ga','Co','Mo','Re','Ot'],r)),k,round(b)); return r
print('raw overlaps: gas ind',WM[gas,0].sum(),'gas not counted',WM[gas&(C!=3),0].sum(),'physicians',100*WM[np.isin(o,[3090,3100]),0].sum()/WM[:,0].sum(),'nurses',100*WM[np.isin(o,[3255]),0].sum()/WM[:,0].sum(),'taxi/shuttle',100*WM[np.isin(o,[9141,9142]),0].sum()/WM[:,0].sum(),'tech industry not tech job',100*WM[np.isin(i,[7380,6490,6695])&~tech,0].sum()/WM[:,0].sum())
T=np.ones(len(d),bool); r=show('ALL',T); print([round(x[2]) for x in r]); pob=d.POBP.to_numpy()
show('India-born',pob==210); show('US-born',pob<60); show('elsewhere',(pob>=60)&(pob!=210))
for n,c in {'Telugu':1730,'Tamil':1765,'Hindi':1350,'Gujarati':1450,'Punjabi':1420,'Malayalam':1750,'Marathi':1440,'Kannada':1737,'Bengali':1380,'Urdu':1360}.items(): show(n,la==c)
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for a,b,c,p in R: Q[a+p][a+b]+=1
P=json.load(open('../ci/pu.json')); cty={k:c.most_common(1)[0][0] for k,c in Q.items() if c.most_common(1)[0][1]/sum(c.values())>.8}
c2n={v:k for k,v in json.load(open('../inc/c2g.json')).items()} if False else {}
def nm(c):
    ks=[k for k in cty if cty[k]==c and P.get(k,[None])[0]]; return c+' '+(P[ks[0]][0] if ks else '?')
d['c']=d.k.map(cty); print('\n## counties n>=250'); co={}
for c,ix in d.groupby('c').indices.items():
    if len(ix)>=250: m=np.zeros(len(d),bool); m[ix]=1; co[c]=(st(m),m)
for c,(s,m) in sorted(co.items(),key=lambda t:-t[1][0][2]): show(nm(c),m)
print('\n## states'); 
for s,ix in sorted(d.groupby('STATE').indices.items(),key=lambda t:-len(t[1])):
    if len(ix)>=150: m=np.zeros(len(d),bool); m[ix]=1; show('st'+str(s),m)
pu={k:st(d.k.to_numpy()==k) for k,ix in d.groupby('k').indices.items() if len(ix)>=100}
for c in (0,1,2,3,5):
    print('\n## top PUMA',NM[c],len(pu))
    for k,s in sorted(pu.items(),key=lambda t:-t[1][0][c][0])[:9]: x=s[0][c]; print(k,(P.get(k,['?'])[0] or '?')[:85],f'{x[0]:.1f}±{x[1]:.1f} n{s[1]} workers {x[2]:.0f}')
print('\n## Edison/Frisco/etc'); 
for n,ks in {'Fremont area':'0600117 0600118 0600121','Edison area':'3400901 3400902 3400903 3400904','Yuba/Sutter':'0610100 0610101'}.items(): show(n,d.k.isin(ks.split()).to_numpy())
for k in pu:
    if re.search('Frisco|Edison|Yuba|Sutter|Bakersfield|Richmond Hill|Ozone|Devon|West Ridge|Iselin|Manteca|Tracy|Greenwood',P.get(k,[''])[0] or ''): show(k+' '+P[k][0],d.k.to_numpy()==k)
