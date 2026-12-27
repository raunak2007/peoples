import pandas as pd,numpy as np,glob,csv,json,re,sys
from collections import defaultdict,Counter
W=['PWGTP']+[f'PWGTP{i}' for i in range(1,81)]
L=[]
for f in sorted(glob.glob('d/*.gz')):
    x=pd.read_csv(f,usecols=['STATE','PUMA','RAC2P19','RAC2P24','ESR','INDP','OCCP','POBP','LANP','AGEP','SCHL','COW']+W,dtype={'PUMA':str},low_memory=False); L.append(x)
d=pd.concat(L,ignore_index=True); d['k']=d.STATE.astype(int).astype(str).str.zfill(2)+d.PUMA.str.zfill(5)
d['tw']=(d.RAC2P19==44)|(d.RAC2P24==4005); print('files',len(L),'rows',len(d),'pop',d.PWGTP.sum(),'taiwanese',d.PWGTP[d.tw].sum())
num=lambda c:pd.to_numeric(d[c],errors='coerce')
e=num('ESR').isin([1,2]); d=d[e].copy(); ind=num('INDP')[e]; d['r']=(ind==8680).to_numpy(); d['bar']=(ind==8690).to_numpy()
WM=d[W].to_numpy(float); r=d.r.to_numpy()
def st(m):
    m=np.asarray(m); a=(WM[m]*r[m][:,None]).sum(0); b=WM[m].sum(0); p=a/b; se=np.sqrt(4/80*((p[1:]-p[0])**2).sum())
    return 100*p[0],164.5*se,int(m.sum()),a[0],b[0]
F=lambda t:f'{t[0]:5.1f}% ±{t[1]:.1f}  n={t[2]} workers={t[3]:.0f}/{t[4]:.0f}'
cn=(~d.tw).to_numpy(); pob=d.POBP.to_numpy()
print('Chinese all',F(st(cn))); print('Taiwanese',F(st(~cn)))
print('mainland-born',F(st(cn&(pob==207)))); print('HK-born',F(st(cn&(pob==209)))); print('US-born',F(st(cn&(pob<60)))); print('foreign-born other',F(st(cn&(pob>=60)&(pob!=207)&(pob!=209))))
la=pd.to_numeric(d.LANP,errors='coerce').to_numpy()
for n,c in(('Cantonese',2050),('Mandarin',2000),('Min Nan',2030),('"Chinese"',1970)): print(n,F(st(cn&(la==c))))
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); C=defaultdict(Counter)
for a,b,c,p in R: C[a+p][a+b]+=1
P=json.load(open('../ci/pu.json')); cty={k:c.most_common(1)[0][0] for k,c in C.items() if c.most_common(1)[0][1]/sum(c.values())>.8}
nm={}
for l in open('../ci/b18.dat'): pass
d['c']=d.k.map(cty)
def tab(col,mn,label,top=30):
    o=[]
    for g,ix in d[cn].groupby(col).indices.items():
        if len(ix)<mn: continue
        m=np.zeros(len(d),bool); m[np.where(cn)[0][ix]]=1; o.append((g,)+st(m))
    o.sort(key=lambda t:-t[1]); print('\n##',label,len(o)); return o
def pn(k): return P.get(k,['?'])[0]
S=tab('STATE',80,'states'); [print(s[0],F(s[1:])) for s in S]
cs=tab('c',120,'counties'); 
def cn_(c): 
    ks=[k for k in cty if cty[k]==c and P.get(k,[None])[0]]; return P[ks[0]][0][:60] if ks else '?'
for t in cs: print(t[0],cn_(t[0]),F(t[1:]))
ps=tab('k',90,'pumas'); print('TOP'); [print(t[0],(pn(t[0]) or '?')[:95],F(t[1:])) for t in ps[:35]]; print('BOTTOM'); [print(t[0],(pn(t[0]) or '?')[:95],F(t[1:])) for t in ps[-20:]]
# origin link
A=re.search(r"A='''(.*?)'''",open('../ci/a.py').read(),re.S).group(1).split('\n'); X=[]
print('\n## origin areas')
for l in A:
    q=l.split('|'); 
    if len(q)<3: continue
    if q[1]=='SCC': ks=[k for k in P if k.startswith('06085') and k!='0608507']
    else: ks=[k for k in P if any(re.match(z+'$',k) for z in q[1].split())]
    m=cn&d.k.isin(ks).to_numpy()
    if m.sum()<60: continue
    s=st(m); X.append((s,list(map(float,q[2].split())),q[0])); 
for s,o,n in sorted(X,key=lambda t:-t[0][0]): print(n,F(s),o)
y=np.array([x[0][0] for x in X]); O=np.array([x[1] for x in X])
print('n areas',len(y),'corr GD,FJ,SH,N,IN',[round(np.corrcoef(y,O[:,i])[0,1],2) for i in range(5)]); T=np.array([not re.search('Queens|Brooklyn|Manhattan|Staten',x[2]) for x in X]); print('excl NYC',[round(np.corrcoef(y[T],O[T,i])[0,1],2) for i in range(5)])
