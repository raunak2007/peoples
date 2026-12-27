import pandas as pd,numpy as np
r=lambda t:pd.read_csv(f'dl/{t}.dat',sep='|',index_col=0).apply(pd.to_numeric,errors='coerce')
b,a=r('b05002'),r('b04006'); d=pd.DataFrame({'pop':b.B05002_E001,'mw':b.B05002_E006,'mm':b.B05002_M006,'nea':b.B05002_E005,'so':b.B05002_E007,'we':b.B05002_E008,'ca':b.B05002_E003,'ab':b.B05002_E013,
 'ger':a.B04006_E042,'gm':a.B04006_M042,'pol':a.B04006_E061,'sc':a[['B04006_E033','B04006_E059','B04006_E065','B04006_E089']].sum(axis=1),'iri':a.B04006_E049,'ita':a.B04006_E051})
for i in d.index[~d.index.str.contains('14000|860Z')]: x=d.loc[i]; print(i,{c:round(100*x[c]/x['pop'],1) for c in d.columns if c not in('pop','mm','gm')},x['pop'],x.mw)
S={c:100*d[c]/d['pop'] for c in d}; D=pd.DataFrame(S); D['pop']=d['pop']; D['n']=d.mw; D['MWofdom']=100*d.mw/(d.mw+d.nea+d.so+d.we)
z=D[D.index.str.startswith('860Z')&(D['pop']>=4000)].copy(); z.index=z.index.str[-5:]; pd.set_option('display.width',220); pd.set_option('display.max_rows',200)
print(len(z)); print(z.sort_values('mw',ascending=False).round(1).to_string())
t=D[D.index.str.startswith('14000')&(D['pop']>=1000)]
for n,q in(('zip',z),('tract',t)): print(n,len(q),q[['mw','ger','pol','sc','iri','ita','nea','so','we','MWofdom']].corr(method='pearson').mw.round(2).to_dict(),'MWofdom:',q[['MWofdom','ger','pol','sc','iri']].corr().MWofdom.round(2).to_dict())
f=np.polyfit(z.ger,z.mw,1); z['res']=z.mw-np.polyval(f,z.ger); print('fit',f); print('more MW than German predicts',z.res.sort_values().tail(7).round(1).to_dict()); print('less',z.res.sort_values().head(9).round(1).to_dict())
print(t.sort_values('mw',ascending=False).head(12).round(1).to_string())
p=pd.read_pickle('sd.pkl'); p=p[p.AGEP>=25]; MW={17,18,19,20,26,27,29,31,38,39,46,55}; p['mw']=p.POBP.isin(MW); w=p.PWGTP
g=lambda c:p.ANC1P.isin(c)|p.ANC2P.isin(c); A={'German':g([32]),'Polish':g([142]),'Scand':g([20,82,89,98]),'Irish':g([50]),'Italian':g([51]),'English':g([22])}
wh=(p.RAC1P==1)&(p.HISP==1); s=lambda m,q:f'{100*w[m&q].sum()/w[q].sum():.1f}'; al=w>0
print('25+ MW share',s(p.mw,al),'white',s(p.mw,wh),'n mw',p.mw.sum(),w[p.mw].sum())
for k,v in A.items(): print(k,'MWborn',s(p.mw,v),'CAborn',s(p.POBP==6,v),'| white w/o',s(p.mw,wh&~v),'| anc share among MWborn white',s(v,wh&p.mw),'CAborn white',s(v,wh&(p.POBP==6)),'NE-born white',s(v,wh&p.POBP.isin([9,23,25,33,34,36,42,44,50])),'n',v.sum())
for lo,hi in((25,44),(45,64),(65,99)): q=p.AGEP.between(lo,hi); print(lo,hi,s(p.mw,q))
print('states',{int(k):round(100*v/w[p.mw].sum()) for k,v in w[p.mw].groupby(p.POBP).sum().sort_values(ascending=False).items()})
