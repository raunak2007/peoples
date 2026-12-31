from cty import *
from scipy import stats
CT={'Fairfield':957419,'Hartford':899498,'NewHaven':864835}
m=R.state=='Connecticut';R.loc[m,'population']=R[m].county.map(CT)
T=T.loc[R.index];tot=T.sum(axis=1);dn=np.array([I[c][1] for c in T.columns]);H=np.where(st=='Haryana')[0]
B=R[(R.indian_residents>=5000)].index;W=np.sqrt(R.indian_residents[B])
print(len(B),'counties; Haryana districts:',sorted(dn[H]))
RG={'North (Ambala, Kurukshetra, Karnal...)':['Ambala','Kurukshetra','Kaithal','Karnal','Yamunanagar','Panchkula'],'West (Sirsa, Fatehabad, Hisar)':['Sirsa','Fatehabad','Hisar'],'Central (Rohtak, Jind, Panipat...)':['Rohtak','Jind','Panipat','Sonipat','Jhajjar','Bhiwani','CharkhiDadri'],'South (Gurgaon, Faridabad, Rewari...)':['Gurgaon','Faridabad','Mewat','Palwal','Rewari','Mahendragarh']}
print('unassigned',set(dn[H])-set(sum(RG.values(),[])))
def sh(j):return T.loc[B].iloc[:,j].sum(axis=1)/tot[B]
P=np.log(sh(np.where(st=='Punjab')[0]));U=np.log(sh(np.where(np.isin(st,['UttarPradesh','MadhyaPradesh','Bihar','Rajasthan']))[0]))
def reg(y):
    X=np.c_[np.ones(len(B)),P,U];b=np.linalg.lstsq(X,y,rcond=None)[0];return b,1-((y-X@b)**2).sum()/((y-y.mean())**2).sum(),y-X@b
def boot(f,n=500):
    r=np.random.default_rng(0);v=[f(r.integers(0,len(B),len(B))) for _ in range(n)];return np.percentile(v,[2.5,97.5]).round(2)
bs={}
allH=T.loc[R.index].iloc[:,H].mul(R.population.fillna(0),axis=0).sum().sum()
for n,d in RG.items():
    j=np.where((st=='Haryana')&np.isin(dn,d))[0];y=np.log(sh(j));b,r2,res=reg(y);c=np.corrcoef(y,P)[0,1];ci=boot(lambda q:np.corrcoef(y.values[q],P.values[q])[0,1]);rho=stats.spearmanr(y,P)[0]
    nf=~R.loc[B,'county'].isin(['Fresno','SanBernardino']).values
    print(f'\n{n}: {len(j)} districts, {100*T.iloc[:,j].mul(R.population.fillna(0),axis=0).sum().sum()/allH:.0f}% of Haryana US ties\n  r with Punjab {c:.2f} CI {ci} rho {rho:.2f}; w/o Fresno+SanBern {np.corrcoef(y[nf],P[nf])[0,1]:.2f}; r with UP/MP/Bihar/Raj {np.corrcoef(y,U)[0,1]:.2f}; Punjab slope {b[1]:.2f} belt slope {b[2]:.2f} R2 {r2:.2f}')
    t=(sh(j)/np.average(sh(j),weights=R.indian_residents[B]));to=(T.iloc[:,j].sum(axis=1)*R.population).loc[B];us=(T.iloc[:,j].sum(axis=1)*R.population).sum()
    print('  most ties:',[f'{R.county[k]} {100*v/us:.1f}%' for k,v in to.sort_values(ascending=False).head(8).items()]);print('  lean:',[f'{R.county[k]},{R.state[k][:4]} {v:.1f}x' for k,v in t.sort_values(ascending=False).head(7).items()]);print('  above what Punjab+belt predict:',[f'{R.county[k]} {np.exp(v):.1f}x' for k,v in res.sort_values(ascending=False).head(6).items()])
    bs[n]=y
print('\nregion intercorr');print(pd.DataFrame({k[:7]:v for k,v in bs.items()}).corr().round(2))
# placebo: same measure for other states' r with Punjab
print('\nplacebo r with Punjab',{s:round(np.corrcoef(np.log(sh(np.where(st==s)[0])),P)[0,1],2) for s in('HimachalPradesh','NCTofDelhi','Chandigarh','UttarPradesh','Rajasthan','Uttarakhand','Gujarat','Bihar')})
# district gradient: ties to Punjab inside India vs. how the district tracks Punjab across US counties
q=S[S.b=='IN'];pj={c for c in I if I[c][0]=='Punjab'};q=q[q.f.isin(pj)&q.f.isin(k.index)].copy();q['w']=q.f.map(u);a=(q.s*q.w).groupby(q.u).sum()/q.w.groupby(q.u).sum()
rows=[(dn[i],a.get(T.columns[i]),np.corrcoef(np.log(T.loc[B].iloc[:,i]/tot[B]+1e-9),P)[0,1],100*(T.iloc[:,i]*R.population).sum()/allH) for i in H]
D=pd.DataFrame(rows,columns=['district','ties_to_Punjab_in_India','r_with_Punjab_in_US','pct_of_Haryana_ties']).sort_values('ties_to_Punjab_in_India',ascending=False);print('\n',D.round(2).to_string(index=False));x=stats.spearmanr(D.iloc[:,1],D.iloc[:,2]);print('district gradient rho %.2f p=%.4f'%x)
