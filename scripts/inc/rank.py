import pandas as pd,glob,json,numpy as np,csv
from collections import defaultdict,Counter
L={k:{int(a):b for a,b in v.items()} for k,v in json.load(open('lab.json')).items()}
pc=defaultdict(Counter)
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[int(r['STATEFP']+r['PUMA5CE'])][r['STATEFP']+r['COUNTYFP']]+=1
nm=json.load(open('../reddy/den.json'))['name']; co={k:c.most_common(1)[0][0] for k,c in pc.items() if c.most_common(1)[0][1]/sum(c.values())>=.6}
d=pd.concat([pd.read_pickle(f) for f in glob.glob('al/*.pkl')],ignore_index=True); d['c']=d.k.map(co); N0=len(d); print('hh',N0,int(d.WGTP.sum()))
inc=d.inc.to_numpy(); w=d.WGTP.to_numpy(float)
def med(ix):
    x=inc[ix];o=np.argsort(x);x=x[o];v=w[ix][o];c=v.cumsum()/v.sum(); m=x[np.searchsorted(c,.5)]
    ne=v.sum()**2/(v**2).sum()/1.3; s=1.645*.5/np.sqrt(ne); return m,x[np.searchsorted(c,max(0,.5-s))],x[min(len(x)-1,np.searchsorted(c,min(1,.5+s)))]
ind=(d.RAC2P19==38)|(d.RAC2P24==4015)
G=[]
def add(kind,s,skip=()):
    g=d.assign(g=s)[s.notna()&d.c.notna()]; 
    for (a,c),ix in g.groupby(['g','c'],observed=True).indices.items(): G.append((kind,a,c,g.index.to_numpy()[ix]))
lab=lambda col,m:d[col].map(L[m])
add('born',lab('POBP','POBP').where(d.POBP>=60)); add('language',lab('LANP','LANP').where(d.LANP>0)); add('ancestry',lab('ANC1P','ANC1P').where(d.ANC1P.between(1,993)))
r=lab('RAC2P19','RAC2P19').where(d.RAC2P19>0).fillna(lab('RAC2P24','RAC2P24').where(d.RAC2P24>0)); add('race',r); add('hisp',lab('HISP','HISP').where(d.HISP>1))
add('white non-Hisp',pd.Series('White',index=d.index).where((d.RAC1P==1)&(d.HISP==1)))
add('WB',pd.Series('West Bengali',index=d.index).where(ind&(d.POBP==210)&(d.LANP==1380)))
add('Indian lang',('Indian '+lab('LANP','LANP')).where(ind&(d.POBP==210)&(d.LANP>0)))
R=[]
for k,a,c,ix in G:
    if len(ix)<25: continue
    m,lo,hi=med(ix); R.append((m,lo,hi,len(ix),int(w[ix].sum()),k,a,nm.get(c,c)+' '+c[:2]))
D=pd.DataFrame(R,columns='med lo hi n hh kind group county'.split()).sort_values('med',ascending=False); D.to_pickle('rank.pkl')
pd.set_option('display.width',220,'display.max_rows',300,'display.max_colwidth',44,'display.float_format','{:.0f}'.format)
print(D[(D.county.str.contains('San Diego'))&(D.kind=='WB')]); s=279298
for mn in(25,50,100,200):
    q=D[D.n>=mn]; print('min n',mn,'communities',len(q),'above SD WB median',(q.med>s).sum()); print(q.head(45 if mn!=100 else 60).to_string())
print('lower bound ranking'); print(D.sort_values('lo',ascending=False).head(40).to_string())
print('lo>SD WB med:',(D.lo>s).sum()); print(D[D.kind=='WB'].to_string())
