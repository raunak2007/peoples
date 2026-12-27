from col import *
nr=pd.read_pickle('near.pkl'); G=['Chinese','Taiw','Indian','Korean','Viet','Filip','Pak/Bang','Japan','Hmong/Camb/Lao']
nr=nr[nr.k.notna()].copy(); nr['pub']=nr.CONTROL==1; nr['za']=nr.groupby(['k','pub']).EFASIAT.transform('sum'); nr['s']=nr.EFASIAT/nr.za
z=nr[(nr.EFASIAT>300)&(nr.s>=.6)].sort_values('EFASIAT',ascending=False)
for r in z.itertuples():
    a=U[(U.k==r.k)&(U.SCH==(2 if r.pub else 3))&(U.CIT<5)&U['as']]; b=a[a.g.isin(G)]
    if len(b)<40: continue
    W=b[w].sum(); ne=W**2/(b[w].astype(float)**2).sum()/1.3; p={g:b[w][b.g==g].sum()/W for g in G}
    print(f"{r.INSTNM[:44]:44s} asshare {r.s:.2f} n{len(b)} named {W/a[w].sum():.2f} wt/IPEDS {W/r.EFASIAT:.2f} |",' '.join(f'{g} {100*p[g]:.0f}±{164.5*np.sqrt(max(p[g]*(1-p[g]),.02)/ne):.0f}' for g in G[:7]))
