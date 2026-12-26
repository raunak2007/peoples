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
sd=d.S.eq('ca')&d.PUMA.astype(int).between(7300,7399); I=IN&(d.POBP==210); J=I&B&sd
q=np.asarray(J); print('SD Bengali n',q.sum(),'hh',w0[q].sum(),'BD-born n',int((B&sd&(d.POBP==202)).sum()))
if q.sum()>1:
    a=med(q); r=med(q,rel); print(a,r); x=inc[q];w=w0[q];o=np.argsort(x);c=w[o].cumsum()/w.sum();print('quartiles',[round(x[o][np.searchsorted(c,p)]) for p in(.25,.75)],'ages med',np.median(ag[q]),'arr2015+',(d.YOEP[q]>=2015).mean(),'BA',(w*(d.SCHL[q]>=21)).sum()/w.sum())
show('SD India-born all',I&sd); show('SD Indian race all',IN&sd); show('SD all Bengali speakers',B&sd)
for n,k in dict(Hindi=1350,Telugu=1730,Tamil=1765,Gujarati=1450,Punjabi=1420,Marathi=1440).items(): show('SD '+n,IN&sd&(d.LANP==k))
for n,s in dict(LAOC=['037','059']).items(): show('LA+OC Bengali',I&B&d.S.eq('ca')&d.PUMA.astype(int).astype(str).str.zfill(5).str[:3].isin(s))
show('SoCal Bengali (LA OC SD IE Ven)',I&B&d.S.eq('ca')&d.PUMA.astype(int).astype(str).str.zfill(5).str[:3].isin(['037','059','065','071','073','111']))
