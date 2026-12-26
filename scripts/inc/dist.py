import json,zipfile,csv,re
src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
c2g=json.load(open('c2g.json')); g2c={v:k for k,v in c2g.items()}
z=zipfile.ZipFile('../hin/IND2.zip'); NM={f['properties']['GID_2']:(f['properties']['NAME_1'],f['properties']['NAME_2']) for f in json.loads(z.read(z.namelist()[0]))['features']}
us=defaultdict(dict); self_={}
for l in open('../hin/in.csv'):
    _,c,u,f,s=l.rstrip().split(',')
    if c=='US': us[f][u]=float(s)
    elif u==f: self_[u]=float(s)
print(len(us),'unmatched',[f for f in us if f not in g2c]); C={g2c[f]:v for f,v in us.items() if f in g2c}
LS={'Punjab':1420,'Gujarat':1450,'AndhraPradesh':1730,'Telangana':1730,'Karnataka':1737,'TamilNadu':1765,'Kerala':1750,'Maharashtra':1440,'WestBengal':1380,**{s:1350 for s in 'UttarPradesh Uttarakhand Bihar Jharkhand Rajasthan MadhyaPradesh Chhattisgarh Haryana HimachalPradesh NCTofDelhi'.split()}}
u={k:1/v for k,v in self_.items()}; rng=np.random.default_rng(0); base=ind&(d.POBP==210)&d.c.isin(list(C)); print('India-born hh in 50 counties',int(d.WGTP[base].sum()),'of',int(d.WGTP[ind&(d.POBP==210)].sum()))
def wm(x,v):
    o=np.argsort(x);c=v[o].cumsum();return x[o][min(len(x)-1,np.searchsorted(c,c[-1]/2))]
out=[];cs=list(C); ci={c:i for i,c in enumerate(cs)}
def run(m,ds,tag):
    ix=np.where(m)[0]; x=inc[ix]; ww=w[ix]; cc=np.array([ci[c] for c in d.c.to_numpy()[ix]]); A=np.array([[C[c].get(q,0) for q in ds] for c in cs]); uu=np.array([u.get(q,np.nan) for q in ds]); uu=np.where(np.isnan(uu),np.nanmedian(uu),uu); uu=np.minimum(uu,np.percentile(uu,99))
    A=A/(A*uu).sum(1,keepdims=True); pop=np.bincount(cc,ww,len(cs)); size=(pop[:,None]*A*uu).sum(0)
    ed=np.arange(0,1.2e6,1500.); bn=np.clip(np.searchsorted(ed,x),0,len(ed)-1); nb=len(ed); rows=np.arange(len(ds))
    def H(k): return np.bincount(cc[k]*nb+bn[k],ww[k],len(cs)*nb).reshape(len(cs),nb)
    def M(h):
        q=(A.T@h).cumsum(1); return ed[(q>=q[:,-1:]/2).argmax(1)]
    al=np.arange(len(ix)); h0=H(al); E=M(h0); B=np.array([M(H(rng.integers(0,len(ix),len(ix)))) for _ in range(80)]); kc=[]
    for r in range(40):
        t=np.zeros(len(cs),bool); t[rng.permutation(len(cs))[:len(cs)//2]]=1; kc.append(pd.Series(M(h0*t[:,None])).corr(pd.Series(M(h0*~t[:,None])),method='spearman'))
    print('max gap vs exact on 5 districts',max(abs(E[j]-wm(x,ww*A[cc,j])) for j in range(min(5,len(ds)))))
    print('\n##',tag,len(ix),'hh; plain median',round(wm(x,ww)),'split-half (counties) rank corr %.2f'%np.nanmean(kc))
    for j,q in enumerate(ds): out.append((tag,*NM[q],E[j],*np.percentile(B[:,j],[5,95]),size[j]))
D0=[q for q in NM if q in self_ or any(q in v for v in C.values())]
for l in sorted(set(LS.values())): run((base&(d.LANP==l)).to_numpy(),[q for q in D0 if LS.get(NM[q][0])==l],L['LANP'][l])
run(base.to_numpy(),D0,'ALL')
O=pd.DataFrame(out,columns='grp state dist med lo hi size'.split()); O.to_pickle('dist.pkl')
for g_,q in O.groupby('grp'):
    big=q[q['size']>=q['size'].sum()/len(q)*.4]; print('\n',g_,'est spread',round(q.med.min()),round(q.med.max())); print(big.sort_values('med',ascending=False).head(12 if g_=='ALL' else 6).round().to_string(header=False)); print('  low:',[(a,round(b)) for a,b in big.sort_values('med')[['dist','med']].head(4).to_numpy()])
q=O[(O.grp!='ALL')]; print('\nTOP overall within-language'); print(q.sort_values('med',ascending=False).head(25).round().to_string())
