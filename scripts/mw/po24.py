import pandas as pd,numpy as np,json
exec(open('it24.py').read().split("p['it']")[0]); p['r']=np.where(p.POBP.isin([129,130]),'PORTUGAL',np.where(p.r=='ITALY','ABR',p.r)); w=p.PWGTP
p['it']=p.ANC1P.isin([84])|p.ANC2P.isin([84]); O=['CA','NE','MW','SO','WE','PORTUGAL','ABR']
def L(n,m):
    m=m&p.it; W=w[m].sum(); ne=W**2/(w[m]**2).sum()/1.5; print(str(n).ljust(20),'tot',W,'n',m.sum(),' '.join(f'{x} {100*(q:=w[m&(p.r==x)].sum()/W):.0f}±{164.5*np.sqrt(max(q,1/ne)*(1-q)/ne):.0f}' for x in O))
A=p.AGEP>=25; pl=p.PUMA==7310
L('county',w>0); L('county25',A); L('PL all',pl); L('PL 25+',pl&A); L('rest 25+',~pl&A); L('65+',p.AGEP>=65)
for k in sorted(p.PUMA.unique()): L(k,(p.PUMA==k)&A)
m=p.it&A; print((100*w[m].groupby(p.POBP).sum()/w[m].sum()).sort_values(ascending=False).head(8).round(1).to_dict())
