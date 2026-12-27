import pandas as pd,numpy as np,json
NE={9,23,25,33,34,36,42,44,50}; MW={17,18,19,20,26,27,29,31,38,39,46,55}; SO={1,5,10,11,12,13,21,22,24,28,37,40,45,47,48,51,54}
p=pd.read_pickle('sd.pkl'); b=p.POBP; p['r']=np.select([b==6,b.isin(NE),b.isin(MW),b.isin(SO),b<60,b==120],['CA','NE','MW','SO','WE','ITALY'],'ABR')
p['it']=p.ANC1P.isin([51,68])|p.ANC2P.isin([51,68]); w=p.PWGTP; P={int(z):v[0] for z,v in json.load(open('../ci/pu.json')).items()}
O=['CA','NE','MW','SO','WE','ITALY','ABR']
def L(n,m):
    m=m&p.it; W=w[m].sum(); ne=W**2/(w[m]**2).sum()/1.5; print(str(n)[:95].ljust(96),'tot',W,'n',m.sum(),' '.join(f'{x} {100*w[m&(p.r==x)].sum()/W:.0f}±{164.5*np.sqrt(max(q:=w[m&(p.r==x)].sum()/W,1/ne)*(1-q)/ne):.0f}' for x in O))
al=w>0; A=p.AGEP>=25; L('all ages',al); L('25+',A)
for lo,hi in((0,24),(25,44),(45,64),(65,99)): L((lo,hi),p.AGEP.between(lo,hi))
print('ALL AGES by puma'); 
for k in sorted(p.PUMA.unique()): L(f'{k} '+str(P.get(600000+int(k)))[18:],p.PUMA==k)
print('25+')
for k in sorted(p.PUMA.unique()): L(f'{k} '+str(P.get(600000+int(k)))[18:],(p.PUMA==k)&A)
m=p.it&A; print('NE states',(100*w[m].groupby(b).sum()/w[m].sum()).sort_values(ascending=False).head(10).round(1).to_dict())
