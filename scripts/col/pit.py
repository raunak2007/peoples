from col import *
nr=pd.read_pickle('near.pkl'); G=list(C)
z=nr[nr.COUNTYCD==42003].assign(ns=lambda x:x.EFASIAT); print(z.sort_values('EFASIAT',ascending=False)[['INSTNM','CONTROL','EFTOTLT','EFASIAT','EFNRALT','EF2MORT','k']].head(12).to_string())
ks=[4201701]; allk=sorted(U[(U.k//100==42017)|(U.k//100==42018)].k.unique()); 
for nmz,sch in(('Pitt/public',2),('CMU/private',3)):
    for lab,kk in(('zone',ks),('all Allegheny PUMAs',z.k.dropna().unique().tolist())):
        for l2,h in(('domestic',U.CIT<5),('all',U.CIT<9)):
            x=U[U.k.isin(kk)&(U.SCH==sch)&h]; a=x[x['as']]; b=a[a.g.isin(G)]; W=b[w].sum()
            if len(b)<15: print(nmz,lab,l2,'n',len(b)); continue
            ne=W**2/(b[w].astype(float)**2).sum()/1.3
            print(nmz,lab,l2,f'n{len(b)}/{len(a)} UGs {x[w].sum()} asian {100*a[w].sum()/x[w].sum():.0f}%',' '.join(f'{g} {100*b[w][b.g==g].sum()/W:.0f}±{164.5*np.sqrt(max((b[w][b.g==g].sum()/W)*(1-b[w][b.g==g].sum()/W),.02)/ne):.0f}' for g in G))
e=pd.read_csv('dl/EF2023A/ef2023a.csv'); 
