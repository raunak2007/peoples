import json,csv,sys,itertools,time,numpy as np
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
O=['Fuzhou','Guangdong','Taiwan','Shanghai area','North','Inland']
P=np.array([
[5.5,3.8,13.5,15,4,3,4.7,3.4,1.8,.8,.3,.1,.1,.4,.5,.4,1.2,.8],
[1.6,5,4,9.5,1.6,4,7.5,7,1.6,1.4,.4,.05,.1,.5,.4,.3,1,.3],
[.1,.3,8.3,11.1,4.1,3.2,6,.6,.1,.1,.7,.05,.02,.5,.1,.6,.1,.1],
[.9,6.7,.6,5,6,2.2,2,4.3,3.9,3.6,3.3,2,1.2,1.2,1.3,1.5,.5,.7],
[.6,9.5,.4,3,10,7.5,.6,9.5,1.5,1.1,.2,.15,.1,.4,3.8,2.8,1.9,1.8],
[.9,6,.5,6,5,6,3,7.5,2,1.6,.4,.2,.3,1,1.3,.7,1.2,.6]])/100
def nn(A,y,it=250):   # multiplicative EM for Poisson mixture: non-negative, fast, vectorised
    x=np.full((A.shape[0],A.shape[1]),y.sum()/A.shape[1]/A.sum(2).mean())
    s=A.sum(2)
    for _ in range(it): x*=np.einsum('dos,ds->do',A,y/np.einsum('do,dos->ds',x,A))/s
    return x
def fit(y,n=300,seed=0):
    r=np.random.default_rng(seed); A=P*np.exp(r.normal(0,.2,(n,)+P.shape))
    yy=r.poisson(np.maximum(y,.3),(n,len(y)))+.3        # sampling noise too
    x=nn(A,yy); return x/x.sum(1,keepdims=True)
D=json.load(open('dre.json')); U={r['surname']:int(r['count']) for r in csv.DictReader(open('../sn/gh.csv'))}
own=json.load(open('../sn/tx.json'))
T={'US 2020 census':[U[s] for s in S]}
for k in ['LOS ANGELES','ORANGE','SANTA CLARA','SAN FRANCISCO','ALAMEDA','SAN MATEO','CONTRA COSTA','SAN DIEGO','SAN BERNARDINO']: T[k]=[D['county'][k].get(s,0) for s in S]
for k in ['IRVINE','CUPERTINO','ARCADIA','FREMONT','SAN JOSE','SUNNYVALE']: T['city '+k]=[D['city'][k].get(s,0) for s in S]
T['SGV 7 cities']=[sum(D['city'][c].get(s,0) for c in('ARCADIA','MONTEREY PARK','SAN GABRIEL','ALHAMBRA','ROWLAND HEIGHTS','TEMPLE CITY','SAN MARINO')) for s in S]
T['TX Harris+FtBend']=[own[s].get('HARRIS',0)+own[s].get('FORT BEND',0) for s in S]
print('%-20s %5s '%('place','n')+' '.join('%-16s'%o for o in O)+' SHidx Nidx')
sh=[S.index(s) for s in('XU','ZHU','SHEN','GU','QIAN')]; no=[S.index(s) for s in('ZHAO','SUN','GUO','GAO')]; ba=[S.index(s) for s in('ZHANG','WANG','LIU','LI')]
for k,y in T.items():
    y=np.array(y,float); q=np.percentile(fit(y),[5,50,95],0)*100
    print('%-20s %5d '%(k[:20],y.sum())+' '.join('%3.0f (%2.0f-%2.0f)     '%(q[1,i],q[0,i],q[2,i]) for i in range(6)),'%.2f±%.2f %.2f±%.2f'%(y[sh].sum()/y[ba].sum(),y[sh].sum()**.5/y[ba].sum(),y[no].sum()/y[ba].sum(),y[no].sum()**.5/y[ba].sum()))
