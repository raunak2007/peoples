import pandas as pd,numpy as np
s=open('dl/b80.txt','rb').read().decode('latin1'); L=[s[i:i+12096] for i in range(0,len(s),12096)]
T=lambda r,b,n:[int(r[b-1+9*i:b+8+9*i]) for i in range(n)]
R=[]
for r in L:
    z=r[82:87]
    if r[9:11]=='35' and z[:3] in('919','920','921'):
        a,g,m,o=T(r,2788,19),T(r,2959,6),T(r,3202,8),T(r,3166,4); R.append(dict(z=z,pop=sum(o),loc=o[0],oos=o[1],p5=sum(m),mv=m[4],mvall=sum(m[3:7]),ger=a[3]+g[2],anc=sum(a)))
d8=pd.DataFrame(R).set_index('z'); print('1980',len(d8),d8.sum().to_dict())
d9,d0=pd.read_pickle('d90.pkl'),pd.read_pickle('d00.pkl'); cz=d0.loc['COUNTY']; d0=d0.drop(['CA','COUNTY'])
r=lambda t:pd.read_csv(f'dl/{t}.dat',sep='|',index_col=0).apply(pd.to_numeric,errors='coerce')
b,a=r('b05002'),r('b04006'); d4=pd.DataFrame({'pop':b.B05002_E001,'mw':b.B05002_E006,'ger':a.B04006_E042}); d4=d4[d4.index.str.startswith('860Z')]; d4.index=d4.index.str[-5:]
print('2000 zcta',d0.sum()[['pop','mw','mv']].to_dict())
f=lambda d,c,e='pop':(100*d[c]/d[e])
o=pd.DataFrame({'p80':d8['pop'],'p90':d9['pop'],'p00':d0['pop'],'mw90':f(d9,'mw'),'mw00':f(d0,'mw'),'mw24':f(d4,'mw'),'n90':d9.mw,'n00':d0.mw,'n24':d4.mw,'mv80':f(d8,'mv','p5'),'mv90':f(d9,'mv','p5'),'mv00':f(d0,'mv','p5'),'mn80':d8.mv,'mn90':d9.mv,'mn00':d0.mv,'g80':f(d8,'ger'),'g90':f(d9,'ger'),'g00':f(d0,'ger'),'g24':f(d4,'ger')})
pd.set_option('display.width',260); q=o[(o.p90>=3000)|(o.p00>=3000)]; print(q.sort_values('mw90',ascending=False).round(1).to_string())
big=o[(o.p90>4000)&(o.p00>4000)]; print(len(big),big[['mw90','mw00','mw24','mv80','mv90','mv00','g80','g90','g00','g24']].corr().round(2).to_string())
for n,d in(('80',d8),('90',d9),('00',d0)): t=d.sum(); print(n,{c:round(100*t[c]/t['pop'],1) for c in('mw','ger','loc') if c in t},'mv%',round(100*t.mv/t.p5,2),'MW share of domestic movers',round(100*t.mv/t.mvall,1))
