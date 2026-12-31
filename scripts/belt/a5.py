from cty import *
CT={'Fairfield':957419,'Hartford':899498,'NewHaven':864835,'NewLondon':268555,'Litchfield':185186,'Middlesex':164245,'Tolland':149788,'Windham':116418}
m=R.state=='Connecticut';R.loc[m,'population']=R[m].county.map(CT);R.loc[m,'indian_residents']=np.nan
print('unmatched',[(a,b,c) for a,b,c in R[R.population.isna()][['county','state','type']].itertuples(index=False)][:40])
GR={'up':['UttarPradesh'],'mp':['MadhyaPradesh'],'haryana':['Haryana']}
T=T.loc[R.index];tot=T.sum(axis=1);nat=(T.mul(R.population.fillna(0),axis=0)).sum();print('Indian residents matched',R.indian_residents.sum())
for n,g in {**GR,'punjab':['Punjab']}.items():
    j=np.isin(st,g);R[n+'_ties']=T.loc[:,j].sum(axis=1)/w[j].sum();R[n+'_pct']=100*T.loc[:,j].sum(axis=1)/tot
    v=R[n+'_ties']*R.population;R[n+'_total']=100*v/v.sum()
    wi=R.indian_residents.fillna(0);R[n+'_lean']=R[n+'_pct']/np.average(R[n+'_pct'],weights=wi)
R.to_pickle('cty.pkl')
B=R[(R.indian_residents>=5000)|(R.state=='Connecticut')&(R.population>8e5)];print('screened counties',len(B),'cover %.0f%% of Indian residents'%(100*B.indian_residents.sum()/R.indian_residents.sum()))
pd.set_option('display.width',220)
for n in GR:
    c=['county','state','indian_residents',n+'_ties',n+'_total',n+'_pct',n+'_lean']
    print('\n=====',n,'most ties overall');print(B.sort_values(n+'_total',ascending=False)[c].head(15).round(1).to_string(index=False))
    print('--- strongest per resident');print(B.sort_values(n+'_ties',ascending=False)[c].head(12).round(1).to_string(index=False))
    print('--- highest lean');print(B.sort_values(n+'_lean',ascending=False)[c].head(8).round(2).to_string(index=False))
q=B.dropna(subset=['indian_residents'])
print('\ncorr of pct w Punjab pct',{n:round(np.corrcoef(np.log(q[n+'_pct']),np.log(q.punjab_pct))[0,1],2) for n in GR},'corr log total w log Indian residents',{n:round(np.corrcoef(np.log(q[n+'_total']),np.log(q.indian_residents))[0,1],2) for n in GR})
# stability: random halves of districts
r=np.random.default_rng(0)
for n,g in GR.items():
    j=np.where(np.isin(st,g))[0];c=[]
    for _ in range(100):
        h=r.permutation(j);x,y=[np.log(T.loc[q.index].iloc[:,a].sum(axis=1)/tot[q.index]) for a in(h[:len(h)//2],h[len(h)//2:])];c.append(np.corrcoef(x,y)[0,1])
    print(n,len(j),'districts, split-half corr of share across counties %.2f'%np.mean(c))
# haryana excluding the three districts bordering Punjab
j=np.isin([I[c][1] for c in T.columns],['Karnal','Kaithal','Kurukshetra','Ambala','Sirsa','Fatehabad','Yamunanagar'])&(st=='Haryana');jj=(st=='Haryana')&~j
R['hsouth']=T.loc[:,jj].sum(axis=1)/w[jj].sum()*R.population;R['hnorth']=T.loc[:,j].sum(axis=1)/w[j].sum()*R.population
print('north Haryana share of Haryana ties %.0f%%'%(100*(T.loc[:,j].mul(R.population.fillna(0),axis=0)).sum().sum()/(T.loc[:,st=='Haryana'].mul(R.population.fillna(0),axis=0)).sum().sum()))
for k in('hnorth','hsouth'):print(k,[f'{a}/{s}' for a,s in R.loc[B.index].sort_values(k,ascending=False)[['county','state']].head(10).itertuples(index=False)])
