from m import *
ks={nm[k]:k for k in Y if k in nm}; print(list(ks))
def reg(st,keys,extra=()):
    I=[i for i,u in enumerate(U) if NM[u][0] in st]
    # within-state share, raw SCI and SCI x users
    for lab,wt in(('raw',np.ones(n)),('users',np.minimum(uu,np.percentile(uu,99)))):
        S={c:(Y[k]*wt)[I]/(Y[k]*wt)[I].sum() for c,k in ks.items()}
        A=np.array(list(S.values())); med=np.median(A,0)
        if lab=='raw':
            print('\n',st,'columns: lean vs median county %, rank of',len(A),'| raw SCI')
            for j in np.argsort(-S[keys[0]]): print(NM[U[I[j]]][1].ljust(24),NM[U[I[j]]][0][:6],*[f'{100*(S[c][j]/med[j]-1):+5.0f}% r{int((A[:,j]>S[c][j]).sum()+1):<3}{int(Y[ks[c]][I[j]]):>7}' for c in keys])
        else:
            print(' ties x users share, top'); 
            for c in keys: print(c,[(NM[U[I[j]]][1],round(100*S[c][j])) for j in np.argsort(-S[c])[:10]])
f=lambda *a:[c for a_ in a for c in ks if c.startswith(a_)]
reg(('Gujarat',),f('Middlesex','Cook','Hudson','Santa','Harris'))
reg(('AndhraPradesh','Telangana'),f('Collin','Denton','Dallas','Middlesex','Santa','Cook'))
