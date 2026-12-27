import json; from col import *
O=json.load(open('ucug.json')); Kc={'Berkeley':600101,'Davis':611301,'Irvine':605924,'Los Angeles':603776,'Merced':604702,'Riverside':606520,'San Diego':607312,'Santa Barbara':608303,'Santa Cruz':608702}
ip=pd.read_pickle('ipeds.pkl'); G=['Chinese','Taiw','Indian','Korean','Viet','Filip','Pak/Bang','Japan','Hmong/Camb/Lao']; E=[]
for c,k in Kc.items():
    o=O[c]; off=[o.get('Chinese',0),o.get('Taiwanese',0),o.get('Asian Indian',0)+o.get('East Indian',0),o.get('Korean',0),o.get('Vietnamese',0),o.get('Filipino',0),o.get('Pakistani',0)+o.get('Bangladeshi',0),o.get('Japanese',0),o.get('Hmong',0)+o.get('Cambodian',0)+o.get('Laotian',0)]
    off=np.array(off,float); P=100*off/off.sum(); t=ip[ip.INSTNM.str.contains('University of California-'+c)]; tot=t.EFTOTLT.iloc[0]
    x=U[(U.k==k)&(U.SCH==2)]
    r=[]
    for a in (x[x['as']],x[x['as']&(x.CIT<5)]): v=np.array([a[w][a.g==g].sum() for g in G]); r.append(100*v/v.sum())
    print(c,'n',len(x[x['as']]),'dom',len(x[x['as']&(x.CIT<5)])); print('  official % of named Asian',P.round().astype(int),'| of all UG',(100*off/tot).round(1),int(tot),o.get('Other Asian')); print('  census all',r[0].round().astype(int),' dom',r[1].round().astype(int))
    if len(x[x['as']])>=150: E+=[(abs(p-q),p,q,g) for p,q,g in zip(P,r[0],G)]
print(G); z=np.array([(e[1],e[2]) for e in E]); print('corr',np.corrcoef(z.T)[0,1],'MAE',np.mean([e[0] for e in E]),'max',max(E)); 
for g in G: v=[e[2]-e[1] for e in E if e[3]==g]; print(g,'bias',round(np.mean(v),1))
