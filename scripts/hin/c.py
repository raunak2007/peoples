from m import *
BL={'Delhi area':0,'UttarPradesh':1,'Uttarakhand':1,'Bihar':2,'Jharkhand':2,'Rajasthan':3,'MadhyaPradesh':4,'Chhattisgarh':4,'Haryana':5}; BN=['Delhi','UP/UK','Bihar/Jh','Rajasthan','MP/CG','Haryana']
ks=[k for k in Y if nm[k] in PU and PU[nm[k]][0]>=100]; names=[nm[k] for k in ks]; YY=np.array([Y[k] for k in ks]); gg=np.array([BL.get(G[a],-1) for a in g])
# controls: log ties to other language states
ctl=['Punjab','Gujarat','Telugu','TamilNadu','Kerala','Maharashtra','WestBengal']
def dens(m,sub): w=uu*m*sub; return np.log((YY*w).sum(1)/w.sum())
one=np.ones(n); 
def resid(sub):
    X=np.array([dens(g==G.index(c),one) for c in ctl]).T; X=X-X.mean(0); D=np.c_[np.ones(len(ks)),X]; A=np.array([dens(gg==q,sub) for q in range(6)]).T
    P=D@np.linalg.solve(D.T@D+.3*np.diag([0]+[1]*len(ctl)),D.T); lev=np.diag(P); r2=1-((A-P@A)**2).sum(0)/((A-A.mean(0))**2).sum(0); R=(A-P@A)/(1-lev)[:,None]; return R,r2
R,r2=resid(one); print(BN,'R2',r2.round(2))
r=np.random.default_rng(0); rel=[];relb=[]; con=lambda R:R-R.mean(1,keepdims=True)
BS=[]
for _ in range(60):
    h=r.integers(0,2,n); a,_=resid(h*1.+1e-9); b,_=resid(1.-h+1e-9); rel.append([np.corrcoef(a[:,q],b[:,q])[0,1] for q in range(6)]); a,b=con(a),con(b); relb.append([np.corrcoef(a[:,q],b[:,q])[0,1] for q in range(6)]); BS.append(con(resid(r.exponential(1,n))[0]))
print('split-half abs',np.mean(rel,0).round(2),'relative within belt',np.mean(relb,0).round(2))
hs=np.array([100*PU[x][1][8]/sum(PU[x][1]) for x in names]); print('corr of overall belt excess w census Hindi%',np.corrcoef(R.mean(1),hs)[0,1].round(2),[np.corrcoef(R[:,q],hs)[0,1].round(2) for q in range(6)])
C=con(R); se=np.std(BS,0)
for i in np.argsort(-hs): print(f'{names[i]:<26}{hs[i]:>3.0f} excess {100*(np.exp(R[i].mean())-1):>4.0f}%',[f'{100*(np.exp(c)-1):+.0f}'+('*' if abs(c)>2*s else '') for c,s in zip(C[i],se[i])])
# robustness: control with census language shares instead
Z=np.array([PU[x][1] for x in names]); Z=Z/Z.sum(1,keepdims=True); D=np.c_[np.ones(len(ks)),Z[:,[0,1,2,3,4,6,7]]]; A=np.array([dens(gg==q,one) for q in range(6)]).T; A2=con(A); R2=A2-D@np.linalg.lstsq(D,A2,rcond=None)[0]; print('agreement with census-language controls',[np.corrcoef(R2[:,q],C[:,q])[0,1].round(2) for q in range(6)])
