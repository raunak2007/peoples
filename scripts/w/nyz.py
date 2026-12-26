exec(open('nyf.py').read().split("\nfor k,c in A.items()")[0])
puma=lambda c:tuple({3:4300,4:4400}[q//100]+q%100 for q in c)
def stat(ps):
    x=pu(*ps); s=x[x.LANP.isin([1970,2000,2050])]; w=s.PWGTP; nm=(s.LANP!=1970); K=s.LANP==2050
    adj=lambda q:min(q[K].sum()/q[nm].sum(),q[K].sum()/(R0(q is w and 'P' or q.name)*q.sum()))
    return s,w,nm,K,adj
ref=pu(4311,4315); ref=ref[ref.LANP.isin([1970,2000,2050])]
def rate(col): return ref.loc[ref.LANP!=1970,col].sum()/ref[col].sum()
print('reference naming rate %.3f'%rate('PWGTP'))
def adjc(ps):
    x=pu(*ps); s=x[x.LANP.isin([1970,2000,2050])]; f=lambda c:(lambda k,n,t:(k/n,min(k/n,k/(rate(c)*t))))(s.loc[s.LANP==2050,c].sum(),s.loc[s.LANP!=1970,c].sum(),s[c].sum())
    v=f('PWGTP'); r=np.array([f(c) for c in R]); m=1.645*np.sqrt(4/80*((r-np.array(v))**2).sum(0)); return s.PWGTP.sum(),v[0],v[1],m[1]
if __name__=='__main__':
    rows=[]
    for k,c in A.items():
        c=c or ALL[k]; T,sv,ad,m=adjc(puma(c)); y=own(c); F,Gd=free(y); lo,mid,hi=fs.fit(y[:8])[1]; rows.append((T,sv,ad,F[1],Gd[1],k in ALL))
        print(k.ljust(38),T,'survey %.2f adj %.2f±%.2f'%(sv,ad,m),'Fuj before %.2f after %.2f (%.2f-%.2f)'%(mid*(1-sv),mid*(1-ad),lo*(1-ad),hi*(1-ad)),'names F %.2f G %.2f'%(F[1],Gd[1]))
    r=np.array([q[:5] for q in rows if not q[5]]); w=r[:,0]
    cc=lambda a,b:np.cov(a,b,aweights=w)[0,1]/np.sqrt(np.cov(a,aweights=w)*np.cov(b,aweights=w))
    print('corr of Cantonese with names Fuj: survey %.2f adj %.2f; with names Guangdong: %.2f %.2f'%(cc(r[:,1],r[:,3]),cc(r[:,2],r[:,3]),cc(r[:,1],r[:,4]),cc(r[:,2],r[:,4])))
