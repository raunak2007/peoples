import pandas as pd,numpy as np
p=pd.read_pickle('sdm.pkl'); w=p.PWGTP; M=p.HISP==2; A=p.AGEP>=25; b=p.POBP
NE={9,23,25,33,34,36,42,44,50}
p['r']=np.select([b==6,b<60,b==303],['CA','OTH_US','MX'],'ABR'); O=['CA','OTH_US','MX','ABR']
def L(n,m,O=O,c='r'):
    m=m&M; W=w[m].sum(); ne=W**2/(w[m]**2).sum()/1.8; q={x:w[m&(p[c]==x)].sum()/W for x in O}; print(str(n).ljust(16),'tot',W,'n',m.sum(),' '.join(f'{x} {100*v:.0f}±{164.5*np.sqrt(max(v,1/ne)*(1-v)/ne):.0f}' for x,v in q.items()))
al=w>0; L('all',al); L('25+',A)
for lo,hi in((0,17),(18,24),(25,44),(45,64),(65,99)): L((lo,hi),p.AGEP.between(lo,hi))
print('share of pop Mexican',w[M].sum()/w.sum(), 'mexico born not HISP2',w[(b==303)&~M].sum(),w[b==303].sum())
p['yr']=pd.cut(p.YOEP,[0,1969,1979,1989,1999,2009,2030],labels=['<70','70s','80s','90s','00s','10+']).astype(str); Y=['<70','70s','80s','90s','00s','10+']; F=b==303
L('entry',F,Y,'yr')
print('naturalized overall',round(100*w[M&F&(p.CIT==4)].sum()/w[M&F].sum()),{y:round(100*w[M&F&(p.yr==y)&(p.CIT==4)].sum()/w[M&F&(p.yr==y)].sum()) for y in Y})
ag=p.AGEP-(2022-p.YOEP); print('arrived <18',round(100*w[M&F&(ag<18)].sum()/w[M&F].sum()),{y:round(100*w[M&F&(ag<18)&(p.yr==y)].sum()/w[M&F&(p.yr==y)].sum()) for y in Y})
print('BA 25+',{x:round(100*w[M&A&(p.r==x)&(p.SCHL>=21)].sum()/w[M&A&(p.r==x)].sum(),1) for x in O},'by entry',{y:round(100*w[M&A&F&(p.yr==y)&(p.SCHL>=21)].sum()/w[M&A&F&(p.yr==y)].sum()) for y in Y},[(y,(M&A&F&(p.yr==y)).sum()) for y in Y])
k=M&p.NOP.between(1,8); g=np.where(p.NOP.isin([1,5,7]),'native parents',np.where(p.NOP.isin([2,3]),'one FB','all FB')); 
print('kids',{x:round(100*w[k&(g==x)].sum()/w[k].sum()) for x in('native parents','one FB','all FB')},k.sum()); k2=k&(p.CIT<=3)
print('median entry',np.nan)
def med(m): x=p.YOEP[m].to_numpy();v=w[m].to_numpy();o=np.argsort(x);return int(x[o][np.searchsorted(v[o].cumsum(),v.sum()/2)])
print('median entry',med(M&F),'BY PUMA: adults born; entry; kids w native parents')
for u in sorted(p.PUMA.unique()):
    q=p.PUMA==u; W=w[M&q].sum(); L(u,q&A); f=M&F&q; kk=k&q; print('     pct Mex',round(100*W/w[q].sum()),'Mex',W,'med',med(f),'nF',f.sum(),{y:round(100*w[f&(p.yr==y)].sum()/w[f].sum()) for y in Y},'natz',round(100*w[f&(p.CIT==4)].sum()/w[f].sum()),'kids native par',round(100*w[kk&(g=='native parents')].sum()/w[kk].sum()),'n',kk.sum(),'allFB',round(100*w[kk&(g=='all FB')].sum()/w[kk].sum()),'BA',round(100*w[M&A&q&(p.SCHL>=21)].sum()/w[M&A&q].sum()))
