import pandas as pd,glob,numpy as np,sys
d=pd.concat([pd.read_pickle(f) for f in glob.glob('st/??.pkl')],ignore_index=True)
A=sum((pd.read_pickle(f) for f in glob.glob('st/all_*.pk')),start=pd.Series(dtype=float)) if 0 else pd.concat([pd.read_pickle(f) for f in glob.glob('st/all_*.pk')]).groupby(level=0).sum()
c=A.cumsum(); print('households total',int(A.sum()),'national median ~',2500*c[c>=A.sum()/2].index[0])
d['inc']=d.HINCP*d.ADJINC/1e6
r19,r24=d.RAC2P19,d.RAC2P24
IN=(r19==38)|(r24==4015); CN=(r19==43)|(r24==4000); TW=(r19==44)|(r24==4005); ch=CN|TW
W=d[[c for c in d if c.startswith('WGTP')]].to_numpy(float); inc=d.inc.to_numpy(); o=np.argsort(inc)
def med(m,x=inc):
    m=np.asarray(m); ix=np.where(m)[0]; ix=ix[np.argsort(x[ix])]; c=W[ix].cumsum(0); t=c[-1]/2; q=x[ix][(c>=t).argmax(0)]; return q[0],1.645*np.sqrt(4/80*((q[1:]-q[0])**2).sum()),len(ix),W[ix,0].sum()
G={'INDIAN all':IN,'CHINESE all (race)':CN,'TAIWANESE (race)':TW}
im=IN&(d.POBP==210); G['Indian born India']=im; G['Indian born US']=IN&(d.POBP<60)
G['Indian born elsewhere (Guyana,Fiji..)']=IN&(d.POBP>=60)&(d.POBP!=210)
for n,k in dict(Hindi=1350,Urdu=1360,Bengali=1380,Punjabi=1420,Konkani=1435,Marathi=1440,Gujarati=1450,Telugu=1730,Kannada=1737,Malayalam=1750,Tamil=1765).items(): G['Indian '+n]=IN&(d.LANP==k)
G['Indian English only']=IN&d.LANP.isna(); 
G['Born mainland']=ch&(d.POBP==207);G['Born HK']=ch&(d.POBP==209);G['Born Taiwan']=ch&(d.POBP==240);G['Chinese/Tw born US']=ch&(d.POBP<60)
G['Chinese born Vietnam/SEA']=ch&d.POBP.isin([247,205,206,223,226,233,236,242,211])
for n,k in dict(Mandarin=2000,Cantonese=2050,MinNan=2030,SaysChinese=1970).items():
    G['Chinese spk '+n]=ch&(d.LANP==k); G['  mainland-born '+n]=ch&(d.POBP==207)&(d.LANP==k)
G['Chinese English only']=ch&d.LANP.isna()
d['rel']=d.inc/d.pmed; rel=d.rel.to_numpy()
from numpy import nan
print(f"{'group':<40}{'median':>9}{'±':>7}{'n':>7}{'hh':>9} | vs local med | HH size, med age, %BA+, %65+, %<30, share CA/NY/NJ/WA/MA | median age25-64")
for n,m in G.items():
    m=np.asarray(m)
    if m.sum()<100: continue
    a,b,k,N=med(m); q=med(m,rel); w=W[m,0]; av=lambda v: (w*v[m]).sum()/w.sum()
    ag=d.AGEP.to_numpy(); wk=m&(ag>=25)&(ag<65); a2=med(wk)
    print(f'{n:<40}{a:>9.0f}{b:>7.0f}{k:>7}{N:>9.0f} | {q[0]:.2f}±{q[1]:.2f} | {av(d.NP.to_numpy()):.1f} {med(m,ag.astype(float))[0]:.0f} {100*av((d.SCHL>=21).to_numpy()):.0f} {100*av(ag>=65):.0f} {100*av(ag<30):.0f} {100*av(d.S.isin(["ca","ny","nj","wa","ma"]).to_numpy()):.0f} | {a2[0]:.0f}±{a2[1]:.0f}')
