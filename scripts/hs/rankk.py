import pandas as pd,numpy as np
c=pd.read_pickle('estk.pkl'); c['r']=c.il/c.al; c['mix']=c[['sz','sn']].mean(axis=1); x=c[(c.st=='CA')&(c.al>=100)&c.sz.notna()&(c.zA>50)]
for k in('sz','sn','mix'): print(k,len(x),'corr %.3f'%np.corrcoef(x.r,x[k])[0,1],'MAE %.3f'%abs(x.r-x[k]).mean(),'lang %.3f est %.3f'%((x.r*x['as']).sum()/x['as'].sum(),(x[k]*x['as']).sum()/x['as'].sum()), 'pct-pt err of school %.1f'%(100*abs(x.r-x[k])*x.pa).mean())
hi=x[x.mix*x.pa>.06]; print('high schools n',len(hi),'pts err',(100*abs(hi.r-hi.mix)*hi.pa).mean(),'bias',(100*(hi.mix-hi.r)*hi.pa).mean())
s=np.where(c.zA>50,c.mix,c.sn); ca=(c.st=='CA')&(c.al>=50); c['S']=np.where(ca,(s+c.r)/2,s); c['I']=100*c.pa*c.S; c['zone']=c.zA>50; c['cnt']=c.I*c.n/100
c=c.sort_values('I',ascending=False); c.to_pickle('rankk.pkl')
print(c.head(100)[['name','city','st','n','pa','sz','sn','r','zone','I','pl']].reset_index(drop=True).round(2).to_string()); c['rk']=range(1,len(c)+1); d=c[(c.city=='San Diego')&(c.st=='CA')]; print(d.head(8)[['rk','name','n','pa','sz','sn','r','I','pl']].to_string())
