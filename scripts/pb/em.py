import json,csv,zipfile,numpy as np
from collections import Counter,defaultdict
from shapely.geometry import shape,Point
import fit2 as G
RG=G.RG; SN=[x for x in "BRAR SIDHU DHALIWAL GILL SEKHON SRAN DEOL GREWAL DHILLON JOHAL PUREWAL SAHOTA SANGHA SANGHERA BAINS HEER DOSANJH ATWAL THANDI SAMRA HOTHI HUNDAL BASRA DHESI HAYER KANG KOONER MINHAS SANDHU RANDHAWA BAJWA KAHLON PANNU CHEEMA CHAHAL AUJLA CHHINA VIRK SOHAL BOPARAI DHINDSA BHULLAR TOOR".split()]
D={tuple(x) for f in('audt','de') for x in json.load(open(f'd_{f}.json'))}
D={(l,f,z) for l,f,c,p,z in D if l in SN and len(z)==3}
F=defaultdict(Counter)
for l,f,z in D: F[z][l]+=1
xy={l.split('\t')[1]:(float(l.split('\t')[10]),float(l.split('\t')[9])) for l in zipfile.ZipFile('../ca/geoCA.zip').read('CA.txt').decode().splitlines()}
z=zipfile.ZipFile('g41_CAN.zip'); cds=[(f['properties']['GID_2'],f['properties']['NAME_2'],shape(f['geometry']).buffer(.005)) for f in json.loads(z.read(z.namelist()[0]))['features']]
C=defaultdict(Counter); cdof={}
for q,c in F.items():
    if q in xy:
        p=Point(xy[q]); 
        for g,n,s in cds:
            if s.contains(p): C[(g,n)].update(c); cdof[q]=g; break
P=[(k,c) for k,c in C.items() if sum(c.values())>=25 and ('CA',k[0]) in G.S]
W=np.array([G.est(('CA',k[0]))[2]/100 for k,_ in P]); X=np.array([[c[s] for s in SN] for _,c in P],float)
def theta(W,X,it=400):
    T=np.tile((X.sum(0)+.5)/(X.sum()+.5*len(SN)),(3,1)); T0=T[0].copy()
    for _ in range(it):
        N=np.zeros_like(T)
        for w,x in zip(W,X):
            r=w[:,None]*T; N+=r/r.sum(0)*x
        T=N+15*T0; T/=T.sum(1,keepdims=True)
    return T
def mix(x,T,prior=None,n0=8,it=200):
    a=np.array([1/3]*3) if prior is None else prior; w=a.copy()
    for _ in range(it): r=w[:,None]*T; w=(r/r.sum(0)*x).sum(1)+n0*a; w/=w.sum()
    return w
T=theta(W,X)
if __name__=='__main__':
    print(len(P),'divisions',int(X.sum()),'names')
    for j,r in enumerate(RG): o=np.argsort(-T[j]/T.mean(0)); print(r,[(SN[i],round(T[j,i]/T.mean(0)[i],1)) for i in o[:9]])
    print('leave-one-out (division, names, facebook, surnames) MA/ML/DO'); e=[]
    for i in np.argsort(-X.sum(1))[:16]:
        t=theta(np.delete(W,i,0),np.delete(X,i,0),200); m=mix(X[i],t); e.append(abs(m-W[i])); print(P[i][0][1],int(X[i].sum()),(100*W[i]).round(),(100*m).round())
    print('mean abs',np.mean(e,0).round(3),'baseline',np.abs(W-np.average(W,axis=0,weights=X.sum(1)))[np.argsort(-X.sum(1))[:16]].mean(0).round(3))
