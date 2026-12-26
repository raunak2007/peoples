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
d=d.copy(); rel=(d.inc/d.pmed).to_numpy(); ag=d.AGEP.to_numpy(); B=d.LANP==1380; w0=W[:,0]
def show(n,m):
    m=np.asarray(m)
    if m.sum()<40: print(n,'n=',m.sum()); return
    a=med(m); q=med(m,rel); w=w0[m]; av=lambda v:round(100*(w*np.asarray(v)[m]).sum()/w.sum()); k=m&(ag>=25)&(ag<65); b=med(k)
    print(f'{n:<34}{a[0]:>8.0f} ±{a[1]:.0f} n={a[2]} hh={a[3]:.0f} | rel {q[0]:.2f}±{q[1]:.2f} | 25-64 {b[0]:.0f}±{b[1]:.0f} | size {(w*d.NP.to_numpy()[m]).sum()/w.sum():.1f} BA {av(d.SCHL>=21)} grad {av(d.SCHL>=22)} 65+ {av(ag>=65)} <30 {av(ag<30)} arrived2015+ {av(d.YOEP>=2015)}')
J=np.asarray(B&(d.POBP==202)); p=d.PUMA.astype(int).astype(str).str.zfill(5); p3=p.str[:3]; pn=p.astype(int)
def ar(s,*l): return np.asarray(d.S.eq(s)&p3.isin(l))
R={'US':J|True}
A={}
for s in 'ny nj ca tx mi pa va md ga fl ma ct il nc wa az oh'.split(): A['state '+s]=np.asarray(d.S.eq(s))
A.update({'NYC':np.asarray(d.S.eq('ny')&pn.between(4100,4599)),'Queens':ar('ny','044'),'Brooklyn':ar('ny','043'),'Bronx':ar('ny','042'),'Manhattan':ar('ny','041'),'Long Island':ar('ny','032','033'),'NY upstate (rest)':np.asarray(d.S.eq('ny')&~pn.between(4100,4599)&~p3.isin(['032','033'])),'Buffalo (Erie)':ar('ny','012'),
'Bay Area':ar('ca','001','013','041','075','081','085'),'LA County':ar('ca','037'),'Orange':ar('ca','059'),'San Diego':ar('ca','073'),'Inland Empire':ar('ca','065','071'),
'Detroit area (Wayne/Macomb/Oakland)':np.asarray(d.S.eq('mi')&p3.isin(['032','030','031','029','033'])),'DC suburbs MD+VA':np.asarray(d.S.isin(['md','va'])),
'Philadelphia':ar('pa','032'),'Dallas (Collin,Dallas,Denton,Tarrant)':np.asarray(d.S.eq('tx')&(p3.isin(['019','023','025'])|p.str[:2].eq('20'))),'Houston (Harris,FtBend)':ar('tx','046','049')})
show('US',J)
for n,m in A.items(): show(n,J&m)
q=J; x=inc[q];w=w0[q];o=np.argsort(x);c=w[o].cumsum()/w.sum();print('quartiles',[round(x[o][np.searchsorted(c,k)]) for k in(.25,.75)])
import json; NM=json.load(open('../ci/pu.json')); st=d.STATE.astype(int).astype(str).str.zfill(2)+p
t=d[J].assign(k=st[J],w=w0[J]).groupby('k').w.agg(['sum','size']).sort_values('size',ascending=False).head(26)
for k,r in t.iterrows(): show(k+' '+(NM[k][0] or '?')[:26 if 0 else 70],np.asarray(st==k)&J)
