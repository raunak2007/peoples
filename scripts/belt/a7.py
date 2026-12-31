from cty import *
CT={'Fairfield':957419,'Hartford':899498,'NewHaven':864835}
m=R.state=='Connecticut';R.loc[m,'population']=R[m].county.map(CT);T=T.loc[R.index];dn=np.array([I[c][1] for c in T.columns])
B=R[R.indian_residents>=5000].index;pop=R.population.fillna(0)
sh=T.loc[B].div(T.sum(axis=1)[B],axis=0);L=np.log(sh+1e-9);pj=st=='Punjab';P=np.log(sh.loc[:,pj].sum(axis=1))
usT=T.mul(pop,axis=0).sum();strength=(M.loc[T.index].mul(pop,axis=0)).sum()/pop.sum()
D=pd.DataFrame({'gid':T.columns,'state':st,'district':dn,'r_us':[np.corrcoef(L.iloc[:,i],P)[0,1] for i in range(L.shape[1])],'us_strength':strength.values,'us_share':(100*usT/usT.sum()).values}).set_index('gid')
top=['Fresno','Sutter','SanJoaquin','Queens','Sacramento','Johnson','SanBernardino','Kern'];hub=[g for g in B if R.county[g] in top and R.state[g] in('California','NewYork','Indiana')]
hs=(T.loc[hub].mul(pop[hub],axis=0)).sum()/usT;D['hub_pct']=100*hs.values
# country profile
c=pd.read_csv('data/raw/sci/gadm2_to_country.csv');c=c[(c.user_country=='IN')&(c.user_region.isin(T.columns))]
C=c.pivot_table(index='user_region',columns='friend_country',values='scaled_sci').reindex(T.columns)
W=['US','CA','GB','IT','AU','NZ','DE','ES','PT','GR','FR','AE','SA','QA','KW','OM','BH','SG','MY','HK','PH','CY','PL','AT','BE','NL','IE','SE','NO','JP','KR']
W=[x for x in W if x in C.columns];Z=np.log(C[W].fillna(1));Z=Z-Z.mean();Z=Z.sub(Z.mean(axis=1),axis=0)  # profile relative to the average Indian district
pc=Z[pj].mean();D['r_world']=[np.corrcoef(Z.loc[g],pc)[0,1] for g in D.index]
D['west']=C[['US','CA','GB','IT','AU','NZ']].mean(axis=1).values/C[['US','CA','GB','IT','AU','NZ']].mean().mean()
for x in('CA','GB','IT','AU'):D[x]=(C[x]/C[x].median()).round(1)
X=D[~D.state.eq('Punjab')&~D.state.eq('Haryana')]
pd.set_option('display.width',230)
print('Punjab districts r_us %.2f-%.2f (self-including), r_world median %.2f, west %.1f, hub_pct %.1f; all-India hub_pct %.1f, medians: r_us %.2f'%(D.r_us[pj].min(),D.r_us[pj].max(),D.r_world[pj].median(),D.west[pj].median(),D.hub_pct[pj].median(),100*usT.mul(hs).sum()/usT.sum(),X.r_us.median()))
f=['state','district','r_us','r_world','us_strength','us_share','hub_pct','west','CA','GB','IT','AU']
print('\nboth tests');print(X[(X.r_us>.6)&(X.r_world>.4)].sort_values('r_us',ascending=False)[f].round(2).to_string(index=False))
print('\nr_us>.6 only');print(X[(X.r_us>.6)&(X.r_world<=.4)].sort_values('us_strength',ascending=False)[f].round(2).head(25).to_string(index=False))
print('\nr_world top, r_us<=.6');print(X[(X.r_us<=.6)].sort_values('r_world',ascending=False)[f].round(2).head(20).to_string(index=False))
g=D.copy();g['w']=g.us_share;print('\nstates');print(g.groupby('state').apply(lambda q:pd.Series({'n':len(q),'r_us_med':q.r_us.median(),'r_world_med':q.r_world.median(),'hub':np.average(q.hub_pct,weights=q.w),'strength':q.us_strength.median(),'west':q.west.median()})).sort_values('r_us_med',ascending=False).round(2).to_string())
D.to_pickle('pj_like.pkl')
