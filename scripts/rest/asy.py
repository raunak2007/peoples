import pandas as pd,numpy as np,glob
src=open('nop.py').read(); exec(src[:src.index("d=pd.concat")]); w='PWGTP'
exec("MET="+src[src.index("MET={")+4:src.index("}",src.index("MET={"))+1]); MET['Orlando/Tampa']='12095 12057 12103 12117'
d=pd.concat([pd.read_pickle(f) for f in glob.glob('asn/*.pkl')],ignore_index=True); d['c']=d.k.map(cty)
c2m={c:n for n,cs in MET.items() for c in cs.split()}; d['m']=d.c.map(c2m).fillna('rest')
C={'Chinese':(43,4000),'Taiwanese':(44,4005),'Indian':(38,4015),'Filipino':(45,4008),'Japanese':(48,4002),'Korean':(49,4003),'Vietnamese':(57,4014),'Pakistani':(54,4019),'Bangladeshi':(39,4016),'Hmong':(46,4001),'Cambodian':(42,4007),'Laotian':(50,4010)}
d['g']=''
for g,(a,b) in C.items(): d.loc[(d.RAC2P19==a)|(d.RAC2P24==b),'g']=g
d=d[d.g!='']; fb=d.CIT>=4; kid=d.NOP.between(1,8)&(d.CIT<=3)
def yr(x):
    x=x.sort_values('YOEP'); W=x[w].sum(); ne=W**2/(x[w]**2).sum()/1.8; cu=x[w].cumsum().to_numpy()/W; h=min(.49,1.645*.5/np.sqrt(ne)); Y=x.YOEP.to_numpy(); q=lambda z:int(Y[min(len(Y)-1,np.searchsorted(cu,z))])
    p=[100*x[w][(x.YOEP>a)&(x.YOEP<=b)].sum()/W for a,b in zip((0,1979,1989,1999,2009),(1979,1989,1999,2009,2030))]
    return q(.5),f'med {q(.5)} ({q(.5-h)}-{q(.5+h)}) '+'/'.join(f'{z:.0f}' for z in p)+f' {W/1e3:.0f}k n{len(x)}'
def im(x):
    if len(x)<60: return 'imm -'
    W=x[w].sum(); ne=W**2/(x[w]**2).sum()/2; q=x[w][x.NOP.isin([4,6,8])].sum()/W; return f'imm {100*q:.0f}±{164.5*np.sqrt(max(q*(1-q),.25/ne)/ne):.0f} (allUS {100*x[w][x.NOP.isin([1,5,7])].sum()/W:.0f}) n{len(x)}'
print('cols pre80/80s/90s/00s/10+')
for g in C:
    G=d.g==g; print('\n##',g,yr(d[G&fb])[1],'|',im(d[G&kid])); L=[]
    for n in list(MET)+['rest']:
        x=d[G&(d.m==n)]; f=x[x.CIT>=4]
        if len(f)>=150: a,b=yr(f); L.append((a,n,b,im(x[x.NOP.between(1,8)&(x.CIT<=3)])))
    for r in sorted(L): print('  ',r[1],r[2],'|',r[3])
LN={1350:'Hindi',1360:'Urdu',1380:'Bengali',1420:'Punjabi',1440:'Marathi',1450:'Gujarati',1730:'Telugu',1737:'Kannada',1750:'Malayalam',1765:'Tamil'}
I=d[d.g=='Indian'].copy(); I['l']=I.LANP.map(LN); A=I[I.AGEP>=18].copy(); A['l2']=np.where(A.LANP.isna(),'English',A.l.fillna('other'))
v=A[A.l2!='English'].groupby(['sn','l2'])[w].sum().reset_index().sort_values(w).drop_duplicates('sn',keep='last').set_index('sn').l2; I['hl']=I.sn.map(v); eng=set(A.sn)-set(v.index); I.loc[I.sn.isin(eng),'hl']='English'
print('\nINDIAN BY LANG'); Fb=I[I.CIT>=4]; K=I[I.NOP.between(1,8)&(I.CIT<=3)]
for l in list(LN.values()): print(l,yr(Fb[Fb.l==l])[1],'| hh',im(K[K.hl==l]))
print('English-only',yr(Fb[Fb.LANP.isna()&(Fb.AGEP>=5)])[1],'| hh',im(K[K.hl=='English']),'kid share',round(100*K[w][K.hl=='English'].sum()/K[w].sum()),'nohl',K.hl.isna().sum())
for l in LN.values():
    L=[]
    for n in MET:
        f=Fb[(Fb.l==l)&(Fb.m==n)]
        if len(f)>=100: a,b=yr(f); L.append((a,n,b,im(K[(K.hl==l)&(K.m==n)])))
    print('\n-',l); [print('  ',r[1],r[2],'|',r[3]) for r in sorted(L)]
