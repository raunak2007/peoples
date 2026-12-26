import sys,json,numpy as np; sys.path.insert(0,'~/oss/peoples/scripts')
import foochow_surnames as f
from concurrent.futures import ProcessPoolExecutor
P8=f.PROFILES; P9=np.hstack([P8,np.array([[.02],[.03],[.03],[10.2]])/100])  # Tsai+Hsu+Hsieh+Kuo
def go(a):
    k,y,t=a; o=[]
    for P,Y in((P8,y),(P9,list(y)+[t])):
        r=np.random.default_rng(1); Y=np.array(Y,float); R=[]
        for _ in range(400):
            z=r.poisson(Y).astype(float); w=1/np.sqrt(np.maximum(z,5)+(.08*z)**2)
            p=P*np.exp(r.normal(0,.2,P.shape)); x=f._nnls(p.T*w[:,None],z*w); R.append([x[0]/max(x[0]+x[1]+x[3],1e-9),x[3]/x.sum(),x[0]/x.sum()])
        o.append(np.percentile(np.array(R)*100,[50,5,95],0).T)
    g=lambda v:'%3.0f(%.0f-%.0f)'%tuple(v)
    return f"{k:22s} n={sum(y):6d} Z/Zh={y[0]/max(1,y[1]):.2f} TWlin~{t*8.3/10.2:.0f}/{y[2]} | FujNonCant before {g(o[0][0])} after {g(o[1][0])} | Taiwan before {g(o[0][1])} after {g(o[1][1])} | Fuj all after {g(o[1][2])}"
if __name__=='__main__':
    N=json.load(open('npi2.json')); T=json.load(open('tw.json')); X=json.load(open('three.json')); hc=json.load(open('hc.json')); D=json.load(open('dre.json'))['county']; S=f.SURNAMES
    A=[('NPI '+k,v[:8],sum(v[8:])) for k,v in N.items()]
    for c in('SAN DIEGO','LOS ANGELES'): A.append(('DRE '+c,[D[c].get(s,0) for s in S],sum(D[c].get(s,0) for s in('TSAI','HSU','HSIEH','KUO'))))
    A.append(('SD NPI+DRE',[a+b for a,b in zip(N['San Diego'][:8],A[-2][1])],sum(N['San Diego'][8:])+A[-2][2]))
    A+=[('Lehigh homes',[sum(X[f'lehigh|{s}'].values()) for s in S],sum(T['Lehigh'])),('Orlando homestead',[sum(X[f'fl58h|{s}'].values()) for s in S],sum(T['Orlando homestead'])),
     ('SE Houston',[9,56,45,74,94,43,49,46],sum(T['SE Houston'])),('Harris',[sum(hc[s].values()) for s in S],sum(T['Harris'])),('Queens homes',list(f.COUNTIES['Queens County, NY']),sum(T['Queens'])),('US 2020 census',list(f.US_2020),12211+18414+7001+7896)]
    with ProcessPoolExecutor(6) as e:
        for l in e.map(go,A): print(l)
