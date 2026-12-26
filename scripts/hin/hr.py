from m import *
ks={nm[k]:k for k in Y if k in nm}; cs=list(ks); ST=np.array([NM[u][0] for u in U])
I=np.where((ST=='Haryana')|np.array([NM[u][1] in('Delhi','NewDelhi','SouthDelhi','WestDelhi','Chandigarh') for u in U]))[0]
H=ST[I]=='Haryana'; wt=np.minimum(uu,np.percentile(uu,99))
T=np.array([Y[ks[c]] for c in cs]); N=T/T.sum(1,keepdims=True)
pj=N[:,ST=='Punjab'].sum(1); hi=N[:,np.isin(ST,['UttarPradesh','MadhyaPradesh','Bihar','Rajasthan'])].sum(1)
a=cs.index('Alameda/California'); S=T[:,I]/T[:,I[H]].sum(1,keepdims=True); med=np.median(S,0)
print('punjab ties rank',(pj>pj[a]).sum()+1,round(pj[a]/np.median(pj),2))
X=np.c_[np.ones(len(cs)),np.log(pj),np.log(hi)]; k=np.arange(len(cs))!=a
LN=np.log(N[:,I]+1e-12); b=np.linalg.lstsq(X[k],LN[k],rcond=None)[0]; R=LN-X@b
q=T[a]*wt; q=q[I]/q[I[H]].sum()
hs=[cs.index(c) for c in cs if c.split('/')[0] in('SanJoaquin','Queens','SantaClara')]
print('raw | lean vs median within Haryana, rank | resid after Punjab+Hindi-belt ties, z | user-weighted share | corr with Punjab ties |',[cs[h] for h in hs])
for j in np.argsort(-S[a]): print(NM[U[I[j]]][1].ljust(14),int(T[a,I[j]]),f'{100*(S[a,j]/med[j]-1):+.0f}% r{(S[:,j]>S[a,j]).sum()+1}',f'{100*(np.exp(R[a,j])-1):+.0f}% z{R[a,j]/R[k,j].std():+.1f}',f'{100*q[j]:.0f}%',round(np.corrcoef(np.log(pj),LN[:,j])[0,1],2),[f'{100*(S[h,j]/med[j]-1):+.0f}' for h in hs])
