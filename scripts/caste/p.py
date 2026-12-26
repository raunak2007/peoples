import re,numpy as np
from scipy.optimize import nnls
v=open('v1.txt' if 0 else 'v01.txt').read(); q=open('v4.txt').read()
nz=lambda s:re.sub('[^a-z]','',s.lower())[:8]
C='TOTAL ST SC BC A B C D E OC'.split()
def tab(no):
    i=[m.start() for m in re.finditer(r'Table- ?TG[A-Z]+ *'+re.escape(no)+' ?:',v)][1]; j=v.index('Note:',i); D={}
    for l in v[i:j].split('\n'):
        m=re.match(r'\s*(\d+)\s+([A-Z][A-Za-z() ]+?)\s{1,}([\d.,]+(?:\s+[\d.,]+){9})\s*$',l) or re.match(r'()\s*(Total)\s+([\d.,]+(?:\s+[\d.,]+){9})\s*$',l)
        if m: D[nz(m[2])]=dict(zip(C,[float(x.replace(',','')) for x in m[3].split()]))
    return D
T={k:tab(k) for k in('7.1','7.2','7.6')}; print({k:len(t) for k,t in T.items()})
P=re.split(r'DISTRICT ABSTRACT[^\n]*\n',q); O={}; HH=[]
for s in P[1:]:
    h=re.search(r'\d*\.? *([A-Z][A-Za-z() ]+)',s[:200]); HH.append(h[1].strip())
    k=nz(h[1]); i=s.index('Total OC'); d={}
    for l in s[i:].split('\n'):
        m=re.match(r'\s*(\d+)\s+(.+?)\s{2,}([\d,]+)\s+([\d.]+)\s+([\d,]+)\s+([\d.]+)\s*$',l)
        if m and int(m[1]) in list(range(19))+[999]: d.setdefault(int(m[1]),int(m[5].replace(',','')))
    O[k]=d
print(HH)
print(len(O),[(k,len(d)) for k,d in O.items() if len(d)<20])
print(sorted(set(O)^set(T['7.1'])))
st=P[0]; bc={}
for m in re.finditer(r'BC-([A-E])\s+([\d,]+)\s+([\d.]+)\s+([\d,]+)\s+([\d.]+)',st): bc[m[1]]=bc.get(m[1],0)+int(m[4].replace(',',''))
print('BC pops',bc,sum(bc.values()))
R=lambda d,c:T['7.1'][d][c]*T['7.2'][d][c]*T['7.6'][d][c]/100
pop=dict(bc,SC=6191294,ST=3708408,OC=5613389)
us={c:pop[c]*R('total',c)/1e4 for c in pop}; tot=sum(us.values()); print({c:(round(u),round(100*u/tot,1)) for c,u in us.items()})
# within OC, district regression
G={'Reddy':[15],'Kamma':[6],'Komati':[9],'Brahmin':[1,2,8,14],'Kapu':[7],'Velama/Raju':[18,10,17],'Muslim':[13],'NoCaste/other':[0,3,4,5,11,12,16,999]}
ds=[d for d in O if d in T['7.1'] and 'OC' in T['7.1'][d]]; 
Y=np.array([R(d,'OC') for d in ds]); N=np.array([sum(O[d].values()) for d in ds],float)
print('rates',sorted([(round(y),d) for y,d in zip(Y,ds)])[::-1])
def fit(G,ix,wt,drop=()):
    X=np.array([[sum(O[d].get(i,0) for i in g)/n for g in G.values()] for d,n in zip(ds,N)])
    k=[i for i in ix if ds[i] not in drop]; w=wt[k]
    b,_=nnls(X[k]*w[:,None],Y[k]*w); s=np.array([sum(sum(O[d].get(i,0) for d in ds) for i in g) for g in G.values()])*b; return b,100*s/s.sum(),X@b
al=np.arange(len(ds)); G2={'Reddy':[15],'Kamma':[6],'Muslim':[13],'Other':[i for i in list(range(19))+[999] if i not in(15,6,13)]}
r=np.random.default_rng(0)
for g in(G,G2):
  for nm,w,drop in(('sqrtN',np.sqrt(N/N.mean()),()),('equal',np.ones(len(ds)),()),('noGHMC',np.sqrt(N/N.mean()),('ghmc',))):
    b,s,p=fit(g,al,w,drop); B=np.array([fit(g,r.choice(al,len(al)),w,drop)[1] for _ in range(400)]); q=np.percentile(B,[10,90],axis=0)
    print(nm,'R2 %.2f'%(1-((Y-p)**2).sum()/((Y-Y.mean())**2).sum())); print('  ',{k:(round(x),round(y),(round(a),round(c))) for k,x,y,a,c in zip(g,b,s,*q)})
print('OC pop %',{k:round(100*sum(sum(O[d].get(i,0) for d in ds) for i in g)/N.sum(),1) for k,g in G.items()})
