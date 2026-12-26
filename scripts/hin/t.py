from m import *
for key in('Alameda','Cook','DuPage'):
    k=[q for q in Y if key in nm.get(q,'')]
    if not k: print('none',key); continue
    y=Y[k[0]]/Y[k[0]].sum(); idx=y/mean
    est=y*uu**1.0; 
    print(nm[k[0]]); o=np.argsort(-Y[k[0]])
    print(' raw top',[(NM[U[i]][1],int(Y[k[0]][i]),round(idx[i],2)) for i in o[:25]])
    big=np.where(y>np.percentile(y,60))[0]; print(' vs avg',[(NM[U[i]][1],NM[U[i]][0][:6],round(idx[i],2)) for i in big[np.argsort(-idx[big])][:22]])
