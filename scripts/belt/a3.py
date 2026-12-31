from prep import *
from scipy import stats
G='data/raw/sci/'
c=pd.read_csv(G+'gadm1_to_country.csv');c=c[(c.user_country=='IN')&(c.friend_country=='US')].copy();c['i']=c.user_region.str[4:-2].astype(int);c['pop']=c.i.map(POP);c['m']=c.scaled_sci*c['pop'];c['share']=100*c.m/c.m.sum();c['popsh']=100*c['pop']/c['pop'].sum();c['name']=c.i.map(NM);c['belt']=c.i.isin(BELT)
print('belt share of US ties %.1f%% vs population %.1f%%'%(c.share[c.belt].sum(),c.popsh[c.belt].sum()));print(c[c.belt].assign(ofbelt=lambda x:100*x.m/x.m.sum()).sort_values('m',ascending=False)[['name','scaled_sci','share','ofbelt','popsh']].round(1).to_string(index=False));print(c[~c.belt].sort_values('m',ascending=False)[['name','scaled_sci','share','popsh']].head(9).round(1).to_string(index=False))
e=pd.read_csv(G+'gadm2_to_country.csv');e=e[(e.user_country=='IN')&(e.friend_country=='US')].copy();g['k']=g.gid;e=e.merge(g,left_on='user_region',right_on='gid');e['i']=e.gid1.str[4:-2].where(e.gid1.str.startswith('IND'));e=e[e.i.notna()];e['i']=e.i.astype(int);print('\ntop belt districts by tie strength (per Facebook user)');print(e[e.i.isin(BELT)].sort_values('scaled_sci',ascending=False)[['name','name1','scaled_sci']].head(25).to_string(index=False))
s=pd.read_csv('sci_in_us.csv');s['i']=s.user_region.str[4:-2].astype(int);u=pd.read_csv('usa1.csv');s['us']=s.friend_region.map(dict(zip(u.gid1,u.name1)));s['m']=s.scaled_sci*s.i.map(POP);M=s.pivot_table(index='us',columns='i',values='m').fillna(0);S=M.div(M.sum(axis=1),axis=0)*100
F=dict(zip(['Alabama','Alaska','Arizona','Arkansas','California','Colorado','Connecticut','Delaware','DistrictofColumbia','Florida','Georgia','Hawaii','Idaho','Illinois','Indiana','Iowa','Kansas','Kentucky','Louisiana','Maine','Maryland','Massachusetts','Michigan','Minnesota','Mississippi','Missouri','Montana','Nebraska','Nevada','NewHampshire','NewJersey','NewMexico','NewYork','NorthCarolina','NorthDakota','Ohio','Oklahoma','Oregon','Pennsylvania','RhodeIsland','SouthCarolina','SouthDakota','Tennessee','Texas','Utah','Vermont','Virginia','Washington','WestVirginia','Wisconsin','Wyoming'],[1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56]));S.index=S.index.map(F)
belt=S[BELT].sum(axis=1)
def wm(q,m):
    k=q[m].notna();return np.average(q[m][k],weights=q.PWGTP[k])
D=pd.DataFrame({'belt':belt,'delhi_har_of_belt':100*(S[25]+S[12]+S[6])/belt,'up_bihar_of_belt':100*(S[34]+S[5])/belt})
t=d.groupby(['STATE','lang']).PWGTP.sum().unstack().fillna(0);T=t[list(LN.values())];T=100*T.div(T.sum(axis=1),axis=0)
nt=A[A.lang.isin(LN.values())].groupby('STATE').size()
print('\nvalidation, states with 200+ sampled adults: Facebook origin share vs census language share')
ok=nt.index[nt>=200];
for l,ii in(('Hindi',BELT),('Telugu',[2,32]),('Gujarati',[11]),('Tamil',[31]),('Punjabi',[28]),('Malayalam',[17]),('Marathi',[20]),('Kannada',[16]),('Bengali',[36])):
    x=S.loc[ok,ii].sum(axis=1);r=stats.pearsonr(x,T.loc[ok,l]);p=stats.spearmanr(x,T.loc[ok,l]);print(f'{l:10} n={len(ok)} r={r[0]:.2f} rho={p[0]:.2f} p={r[1]:.3g}')
H=A[A.lang=='Hindi'];O=A[A.lang.isin([l for l in LN.values() if l!='Hindi'])];nh=H.groupby('STATE').size();K=nh.index[nh>=100]
print('\nstates',len(K),'with 100+ sampled Hindi-speaking adults; belt share range',belt[K].min().round(1),belt[K].max().round(1))
rows=[]
for m in('lnearn','ba','grad','tech','engvw','emp','cit','pov','AGEP','yrs','male'):
    def z(B):
        if m=='lnearn':B=B[B.ft].assign(lnearn=lambda x:np.log(x.earn.clip(lower=1000)))
        return B.groupby('STATE')[[m,'PWGTP']].apply(lambda q:wm(q,m))
    h=z(H)[K];o=z(O)[K]
    for nme in('belt','delhi_har_of_belt'):
        x=D.loc[K,nme];r=stats.pearsonr(x,h);rs=stats.spearmanr(x,h);dd=stats.pearsonr(x,h-o);ot=stats.pearsonr(x,o);w=np.sqrt(nh[K]);xc=x-np.average(x,weights=w);hc=h-np.average(h,weights=w);rw=(w*xc*hc).sum()/np.sqrt((w*xc**2).sum()*(w*hc**2).sum())
        rows.append((nme,m,r[0],r[1],rs[0],rw,dd[0],dd[1],ot[0]))
R_=pd.DataFrame(rows,columns=['origin','metric','r','p','spearman','r_weighted','r_vs_gap_to_other_Indians','p_gap','r_same_metric_other_Indians']).sort_values(['origin','p']);print(R_.round(3).to_string(index=False))
print('\n=====ROBUSTNESS')
hy=S[12];nb=[i for i in BELT if i not in(12,6)];S2=S.drop(columns=[12,6,28]);b2=100*S2[nb].sum(axis=1)/S2.sum(axis=1)
for a,x,l in(('Haryana share vs Punjabi',hy,'Punjabi'),('Haryana share vs Hindi',hy,'Hindi'),('belt w/o Haryana,Chandigarh vs Hindi',S[nb].sum(axis=1),'Hindi'),('same, vs Punjabi',S[nb].sum(axis=1),'Punjabi')):
    r=stats.pearsonr(x[ok],T.loc[ok,l]);print(a,'r=%.2f p=%.3g'%r)
T2=T.drop(columns='Punjabi');T2=100*T2.Hindi/T2.sum(axis=1);r=stats.pearsonr(b2[ok],T2[ok]);print('Punjab/Haryana/Chandigarh and Punjabi all removed: belt vs Hindi r=%.2f p=%.3g rho=%.2f'%(r[0],r[1],stats.spearmanr(b2[ok],T2[ok])[0]))
print('range',b2[K].min().round(1),b2[K].max().round(1))
O2=O[O.lang!='Punjabi'];out=[]
for m in('lnearn','ba','grad','tech','engvw','emp','cit','pov','AGEP','yrs','male'):
    def z(B):
        if m=='lnearn':B=B[B.ft].assign(lnearn=lambda x:np.log(x.earn.clip(lower=1000)))
        return B.groupby('STATE')[[m,'PWGTP']].apply(lambda q:wm(q,m))
    h=z(H)[K];o=z(O2)[K];r=stats.pearsonr(b2[K],h);q=stats.pearsonr(b2[K],h-o);out.append((m,r[0],r[1],stats.spearmanr(b2[K],h)[0],q[0],q[1]))
print(pd.DataFrame(out,columns=['metric','r','p','rho','r_gap_vs_other_nonPunjabi','p_gap']).sort_values('p').round(3).to_string(index=False))
