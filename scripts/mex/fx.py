import json,sys,os,numpy as np
from scipy.optimize import nnls
J=json.load(open('./mex/agg.json')); N=J['N']; ids=sorted(N,key=lambda k:int(k[4:])); nm=[N[i] for i in ids]
A={}; 
for f,s,v in J['A']: A.setdefault(f,{})[s]=v
K=np.zeros((32,32)); 
for u,f,v in J['K']: K[ids.index(u),ids.index(f)]=v
K=(K+K.T)/2
def fit(y,r=None,lam=.1):
    y=y.copy(); n=32
    if r is not None: y=y*np.exp(r.normal(0,.08,n))
    w=1/np.maximum(y,y.max()*.03); ix=r.choice(n,n) if r is not None else np.arange(n)
    D=np.diag(K); B=K*w[:,None]; P=lam*np.eye(n)*np.median(K.sum(0))/y.mean()*0+lam*np.eye(n)*(np.median(np.abs(B[ix]).sum(0)))
    P=lam*(np.eye(n)-1/n)*np.median(B.sum(0))
    x,_=nnls(np.r_[B[ix],P],np.r_[(y*w)[ix],np.zeros(n)]); return 100*x/x.sum()
sys.path.insert(0,'../pb'); os.chdir('../pb'); from reg import cty
PL='SanDiego/California;Imperial/California;LosAngeles/California;Orange/California;Riverside/California;Fresno/California;SantaClara/California;Alameda/California;Ventura/California;Monterey/California;Sonoma/California;Cook/Illinois;Kane/Illinois;Queens/NewYork;Kings/NewYork;Bronx/NewYork;Richmond/NewYork;Passaic/NewJersey;Dallas/Texas;Harris/Texas;Travis/Texas;Bexar/Texas;ElPaso/Texas;Hidalgo/Texas;Maricopa/Arizona;Clark/Nevada;Denver/Colorado;King/Washington;Yakima/Washington;Multnomah/Oregon;Fulton/Georgia;Gwinnett/Georgia;Mecklenburg/NorthCarolina;Durham/NorthCarolina;Philadelphia/Pennsylvania;Allegheny/Pennsylvania;Milwaukee/Wisconsin;Marion/Indiana'.split(';')
V={'LosAngeles':dict(Jalisco=18.9,Michoacán=12.6,Puebla=8.8,Guerrero=6.1,Oaxaca=5.9,Zacatecas=5.2,Guanajuato=5.1,Sinaloa=3.5,Nayarit=3.2),'Cook':dict(Durango=5,Veracruz=4.9,Zacatecas=4.8,Puebla=4.6),'Queens':dict(Puebla=45,Oaxaca=11),'Dallas':dict(SanLuisPotosí=13.7,Zacatecas=8.4,México=7.9),'Harris':dict(SanLuisPotosí=13.7,Guanajuato=12,Tamaulipas=8.6,NuevoLeón=8.4),'SanDiego':dict(Michoacán=13.8),'Fresno':dict(Michoacán=23)}
def run(lam,show):
    E=[];X=[];Y=[]
    for n,(c,k) in zip(PL,cty('USA',PL)):
        d=A.get(k[1])
        if not d: print(n,'-'); continue
        y=np.array([d.get(i,0) for i in ids]); r=np.random.default_rng(0); B=np.array([fit(y,r,lam) for _ in range(40)]); b=B.mean(0); q=(np.percentile(B,90,axis=0)-np.percentile(B,10,axis=0))/2
        if show: o=np.argsort(-b)[:9]; print(f"{n[:22]:<23}{y.mean():>7.0f} "+', '.join(f'{nm[i][:11]} {b[i]:.0f}±{q[i]:.0f}' for i in o))
        t=V.get(n.split('/')[0]) 
        if t:
            for s,v in t.items(): X.append(v); Y.append(b[nm.index(s)]); E.append((n[:8],s[:9],v,round(float(b[nm.index(s)]),1)))
    X,Y=np.array(X),np.array(Y); print('lam',lam,'corr %.2f MAE %.1f'%(np.corrcoef(X,Y)[0,1],abs(X-Y).mean())); return E
if __name__=='__main__':
    l=float(sys.argv[1]); E=run(l,l==.02)
    if l==.02: print(E)
