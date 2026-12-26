import json,zipfile,numpy as np
from collections import defaultdict
from scipy.optimize import nnls
z=zipfile.ZipFile('PHL1.zip'); N={f['properties']['GID_1'].split('_')[0]:f['properties']['NAME_1'] for f in json.loads(z.read(z.namelist()[0]))['features']}
st=lambda u:'.'.join(u.split('.')[:2]).split('_')[0]
us=defaultdict(dict); mm=[]
for l in open('ph.csv'):
    _,c,u,f,s=l.rstrip().split(',')
    if c=='PH': mm.append((u,f,float(s)))
    else: us[(c,f)][u]=float(s)
RG={'Ilocos/Cagayan':'IlocosNorte IlocosSur LaUnion Pangasinan Abra Cagayan Isabela NuevaVizcaya Quirino Batanes Benguet MountainProvince Ifugao Kalinga Apayao','Metro Manila':'MetropolitanManila','C. Luzon':'Pampanga Bulacan Tarlac NuevaEcija Bataan Zambales Aurora','Calabarzon/Mimaropa':'Cavite Laguna Batangas Rizal Quezon OrientalMindoro OccidentalMindoro Marinduque Romblon Palawan','Bicol':'Albay CamarinesNorte CamarinesSur Catanduanes Masbate Sorsogon','W. Visayas':'Iloilo Capiz Aklan Antique Guimaras NegrosOccidental','C/E Visayas':'Cebu Bohol NegrosOriental Siquijor Leyte SouthernLeyte Samar EasternSamar NorthernSamar Biliran'}
lab={k:next((r for r,v in RG.items() if n in v.split()),'Mindanao') for k,n in N.items()}; R=list(RG)+['Mindanao']
print({n for k,n in N.items() if lab[k]=='Mindanao'})
W=defaultdict(float); ids=sorted(N,key=lambda k:int(k[4:]))
usa=[k for k in us if k[0]=='US']
for k in usa:
    t=sum(us[k].values()); 
    for u,s in us[k].items(): W[u]+=(s/t)**1
W={u:w**.5 for u,w in W.items()}; T=defaultdict(float)
for u,w in W.items(): T[st(u)]+=w
ix={k:i for i,k in enumerate(ids)}; n=len(ids); K=np.zeros((n,n))
for u,f,s in mm:
    a,b=st(u),st(f)
    if u in W and f in W: K[ix[a],ix[b]]+=s*W[u]*W[f]/T[a]/T[b]
ok=[i for i in range(n) if T[ids[i]]>0]; K=K[np.ix_(ok,ok)]; ids=[ids[i] for i in ok]; n=len(ids); ix={k:i for i,k in enumerate(ids)}; g=np.array([R.index(lab[k]) for k in ids])
def vec(d):
    y=np.zeros(n)
    for u,s in d.items():
        if u in W: y[ix[st(u)]]+=s*W[u]/T[st(u)]
    return y
def fit(y,r=None):
    if r is not None: y=y*np.exp(r.normal(0,.08,n))
    w=1/np.maximum(y,y.max()*.03); j=r.choice(n,n) if r is not None else np.arange(n)
    x,_=nnls(np.r_[(K*w[:,None])[j],.003*np.eye(n)*np.median((K*w[:,None]).sum(0))],np.r_[(y*w)[j],np.zeros(n)]); return 100*np.bincount(g,weights=x,minlength=8)/x.sum(),x
nm={}
for l in open('pl.txt'):
    a=l.split(); 
    if a[1]!='None': nm[a[1]]=a[0]
rows=[(nm.get(k[1]),k) for k in us if k[1] in nm]
for c in('AE','SA'):
    ks=[k for k in us if k[0]==c]; D=defaultdict(float)
    for k in ks:
        for u,s in us[k].items(): D[u]+=s/len(ks)
    us[(c,'avg')]=D; rows.append((c+' avg',(c,'avg')))
print(R); res={}
for name,k in sorted(rows):
    y=vec(us[k]); r=np.random.default_rng(0); B=[]; X=0
    for _ in range(25): a,x=fit(y.copy(),r); B.append(a); X=X+x
    B=np.array(B); q=(np.percentile(B,90,axis=0)-np.percentile(B,10,axis=0))/2; X=100*X/X.sum(); o=np.argsort(-X)[:5]
    print(f"{name[:24]:<25}{y.mean():>6.0f}",B.mean(0).round().astype(int),'±',q.round().astype(int),', '.join(f'{N[ids[i]]} {X[i]:.0f}' for i in o))
