import pandas as pd,numpy as np,glob,csv,json,re
from collections import defaultdict,Counter
d=pd.concat([pd.read_pickle(f) for f in glob.glob('all/*.pkl')],ignore_index=True)
o,i=d.OCCP.to_numpy(),d.INDP.to_numpy(); w=d.PWGTP.to_numpy(float); h=d.HISP.to_numpy()
tech=((o>=1005)&(o<=1108))|(o==110)|(o==1400); med=((o>=3000)&(o<=3655))|(o==350)
NM=['construct','restaur','factory','farm','clean/landsc','truck','warehouse','medical','tech','other']
C=np.select([o==9130,tech,med,i==770,i==8680,(i>=1070)&(i<=3990),(i>=170)&(i<=290)&~np.isin(i,[190,270,280]),np.isin(i,[7690,7770,9290]),np.isin(i,[6390,6380])],[5,8,7,0,1,2,3,4,6],9)
def st(m):
    ix=np.where(m)[0]; b=w[ix].sum(); p=np.bincount(C[ix],w[ix],10)/b; ne=b*b/(w[ix]**2).sum(); return 100*p,164.5*1.35*np.sqrt(p*(1-p)/ne),len(ix),b
def show(n,m):
    p,e,k,b=st(m); print(n[:46].ljust(46),' '.join(f'{a[:4]}{x:5.1f}±{y:<3.1f}' for a,x,y in zip(NM,p,e)),k,round(b))
A=lambda a,b:(d.RAC2P19.to_numpy()==a)|(d.RAC2P24.to_numpy()==b)
mx=h==2; pob=d.POBP.to_numpy(); T=np.ones(len(d),bool)
show('ALL WORKERS',T); show('CHECK Indian (26.3 tech,12.2 med,1.2 truck)',A(38,4015)); show('CHECK Chinese (8.7 rest)',A(43,4000))
show('MEXICAN',mx); show(' born Mexico',mx&(pob==303)); show(' US-born',mx&(pob<60)); sx=d.SEX.to_numpy(); show(' men',mx&(sx==1)); show(' women',mx&(sx==2)); show(' born Mexico men',mx&(sx==1)&(pob==303)); show(' born Mexico women',mx&(sx==2)&(pob==303))
la=d.LANP.to_numpy()
for n,m in {'Puerto Rican':h==3,'Cuban':h==4,'Dominican':h==5,'Guatemalan':h==7,'Honduran':h==8,'Salvadoran':h==11,'Filipino':A(45,4008),'Vietnamese':A(57,4014),'Korean':A(49,4003),'Pakistani':A(54,4019),'Bangladeshi':A(39,4016),'Hmong':A(46,4001)}.items(): show(n,m)
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for a,b,c,p in R: Q[int(a+p)][a+b]+=1
P={int(k):v for k,v in json.load(open('../ci/pu.json')).items()}; cty={k:c.most_common(1)[0][0] for k,c in Q.items() if c.most_common(1)[0][1]/sum(c.values())>.8}
c=d.k.map(cty); X=d[mx].groupby(c[mx]).indices; mi=np.where(mx)[0]
fn={}
for k,v in cty.items():
    if P.get(k,[None])[0]: fn.setdefault(v,P[k][0])
print('\n## counties'); z=sorted(X.items(),key=lambda t:-w[mi[t[1]]].sum())
def mk(ix): m=np.zeros(len(d),bool); m[mi[ix]]=1; return m
for a,ix in z[:48]: show(a+' '+fn.get(a,'?'),mk(ix))
print('\n## states'); 
for a,ix in sorted(d[mx].assign(s=d.k[mx]//100000).groupby('s').indices.items(),key=lambda t:-len(t[1]))[:26]: show('st%d'%a,mk(ix))
pu={k:st(mk(ix)) for k,ix in d[mx].groupby('k').indices.items() if len(ix)>=200}
for q in range(9):
    print('\n## top PUMA',NM[q],len(pu)); 
    for k,s in sorted(pu.items(),key=lambda t:-t[1][0][q])[:6]: print(k,(P.get(k,['?'])[0] or '?')[:80],f'{s[0][q]:.1f}±{s[1][q]:.1f} n{s[2]} workers {s[0][q]*s[3]/100:.0f}')
