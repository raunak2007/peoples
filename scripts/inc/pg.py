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
reg={'Bay Area':['06001','06013','06041','06075','06081','06085'],'LA/Orange':['06037','06059'],'Inland Empire':['06065','06071'],'Sacramento/Yuba':['06067','06113','06101','06061','06115'],'Central Valley':['06019','06029','06077','06099','06107','06047','06039'],'Seattle area':['53033','53061','53053'],'NYC':['36005','36047','36061','36081','36085'],'Long Island':['36059','36103'],'Central NJ':['34023','34035','34021','34025'],'North NJ':['34003','34013','34017','34027','34031','34039'],'DC suburbs':['51059','51107','51153','24031','24033','51013','24027'],'Chicago area':['17031','17043','17097','17197','17089'],'Dallas area':['48085','48113','48121','48439'],'Houston area':['48201','48157','48339'],'Atlanta area':['13121','13089','13067','13135','13117','13057'],'Boston area':['25017','25025','25021','25009'],'Philadelphia area':['42101','42091','42017','42045','42029'],'Detroit area':['26163','26125','26099'],'San Diego':['06073'],'Indianapolis':['18097','18057','18063','18081']}
rg={c:r for r,l in reg.items() for c in l}; 
for n,l in(('Punjabi',1420),('Gujarati',1450)):
    m=ind&(d.POBP==210)&(d.LANP==l); us=med(np.where(m)[0]); print('\n##',n,'US',[round(z) for z in us],m.sum())
    for col,mn in(('r',40),('c',30)):
        s=d.c.map(rg) if col=='r' else d.c; T=[]
        for c,ix in d[m].groupby(s[m]).groups.items():
            ix=np.asarray(ix)
            if len(ix)<mn: continue
            allm=d.index[(s==c)].to_numpy(); a=med(ix); T.append((a[0],a[1],a[2],len(ix),round(w[ix].sum()),a[0]/med(allm)[0],c if col=='r' else nm.get(c,c)+' '+c[:2]))
        for t in sorted(T,reverse=True)[:22]: print('%8.0f [%.0f-%.0f] n=%d hh=%d x%.2f %s'%t)
        if len(T)>22: print(' ...lowest',[(round(t[0]),t[3],t[6]) for t in sorted(T)[:6]])
