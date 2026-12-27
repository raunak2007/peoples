import pandas as pd,numpy as np
s=open('dl/b80.txt','rb').read().decode('latin1'); R=[]
T=lambda r,b,n:[int(r[b-1+9*i:b+8+9*i]) for i in range(n)]
for i in range(0,len(s),12096):
    r=s[i:i+12096]; z=r[82:87]
    if r[9:11]=='35' and z[:3] in('919','920','921'):
        a,g,m,o=T(r,2788,19),T(r,2959,6),T(r,3202,8),T(r,3166,4); R.append(dict(z=z,pop=sum(o),p5=sum(m),mNE=m[3],mSO=m[5],mWE=m[6],mAB=m[7],ab=o[3],ita=a[7]+g[4]))
d8=pd.DataFrame(R).set_index('z'); d9,d0=pd.read_pickle('e90.pkl'),pd.read_pickle('e00.pkl'); d0=d0.drop(['CA','COUNTY'])
r=lambda t:pd.read_csv(f'dl/{t}.dat',sep='|',index_col=0).apply(pd.to_numeric,errors='coerce')
b,a=r('b05002'),r('b04006'); g=lambda k:b['B05002_E'+k]
d4=pd.DataFrame({'pop':g('001'),'ne':g('005'),'so':g('007'),'we':g('008'),'ab':g('013'),'loc':g('003'),'ita':a.B04006_E051,'amer':a.B04006_E005,'scir':a.B04006_E066,'eng':a.B04006_E036,'irish':a.B04006_E049,'rus':a.B04006_E064}); 
M=pd.DataFrame({'ne':b.B05002_M005,'so':b.B05002_M007,'we':b.B05002_M008}); cty=d4.loc['0500000US06073']; k=d4.index.str.startswith('860Z'); d4,M=d4[k],M[k]; d4.index=d4.index.str[-5:]; M.index=M.index.str[-5:]
mil=['92136','92135','92055','92145','92134','92140','92147','92155','92068']
f=lambda d,c,e='pop':100*d[c]/d[e]; pd.set_option('display.width',220)
for n,d in(('80',d8),('90',d9),('00',d0),('24',None)):
    if d is None: print('24 cty',(100*cty/cty['pop']).round(1).to_dict(),cty[['ne','so','we','ab']].to_dict()); continue
    t=d.sum(); print(n,{c:round(100*t[c]/t['pop'],1) for c in('ne','so','we','ab','loc','ita') if c in t},{c:int(t[c]) for c in('ne','so','we','ab','mNE','mSO','mWE') if c in t},{c:round(100*t[c]/t.p5,2) for c in('mNE','mSO','mWE')})
for c,m in(('ne','mNE'),('so','mSO'),('we','mWE')):
    o=pd.DataFrame({'p90':d9['pop'],'s90':f(d9,c),'s00':f(d0,c),'s24':f(d4,c),'moe':100*M[c]/d4['pop'],'n90':d9[c],'n00':d0[c],'n24':d4[c],'mv80':f(d8,m,'p5'),'mv90':f(d9,m,'p5'),'mv00':f(d0,m,'p5'),'mn80':d8[m],'mn90':d9[m],'mn00':d0[m],'ita90':f(d9,'ita'),'ita24':f(d4,'ita')})
    q=o[~o.index.isin(mil)]; print('\n=====',c,'military:',o.loc[[x for x in mil[:4]],['s90','s24']].round(1).to_dict('index'))
    x=q[q.p90>4000]; print('by 1990\n',x.sort_values('s90',ascending=False).head(13).round(1).to_string()); y=q[d4['pop'].reindex(q.index)>4000]; print('by 2024\n',y.sort_values('s24',ascending=False).head(13).round(1).to_string())
    print('low24',y.s24.sort_values().head(4).round(1).to_dict()); print('n24',y.n24.sort_values(ascending=False).head(6).to_dict())
    for w in('mn80','mn90','mn00'): print(w,q[w].sort_values(ascending=False).head(7).to_dict())
    print('rate80',q[d8['pop'].reindex(q.index)>4000].mv80.sort_values(ascending=False).head(7).round(1).to_dict(),'rate00',q[d0['pop'].reindex(q.index)>4000].mv00.sort_values(ascending=False).head(6).round(1).to_dict())
    x=q[(q.p90>4000)&q.s24.notna()]; dd=(x.s24-x.s90).sort_values(); print('fell',dd.head(6).round(1).to_dict(),'held',dd.tail(6).round(1).to_dict())
    A=d4[(d4['pop']>4000)&~d4.index.isin(mil)]; S=A[['ne','so','we','ita','amer','scir','eng','irish','rus']].div(A['pop'],axis=0); print('corr24',S.corr()[c].round(2).to_dict())
    print('corr ita90',q[q.p90>4000][['s90','ita90']].corr().iloc[0,1].round(2))
p=pd.read_pickle('sd.pkl'); p=p[p.AGEP>=25]; w=p.PWGTP
G={'NE':[9,23,25,33,34,36,42,44,50],'SO':[1,5,10,11,12,13,21,22,24,28,37,40,45,47,48,51,54],'WE':[2,4,8,15,16,30,32,35,41,49,53,56]}
wh=(p.RAC1P==1)&(p.HISP==1);bl=(p.RAC1P==2); h=p.HISP>1; it=(p.ANC1P==51)|(p.ANC2P==51); S=lambda m,q:round(100*w[m&q].sum()/w[q].sum(),1); al=w>0
for n,c in G.items():
    m=p.POBP.isin(c); v=w[m].groupby(p.POBP).sum().sort_values(ascending=False)/w[m].sum()*100; print(n,'adults',S(m,al),v.head(6).round(0).to_dict(),'white',S(wh,m),'black',S(bl,m),'hisp',S(h,m),'BA',S(p.SCHL>=21,m),'age',[S(m,p.AGEP.between(*t)) for t in((25,44),(45,64),(65,99))],'italian->',S(m,it),'black->',S(m,bl),'white->',S(m,wh))
