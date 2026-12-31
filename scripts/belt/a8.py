import pandas as pd,numpy as np,re,os,csv,datetime,difflib,sys
from scipy import stats
D=pd.read_pickle('pj_like.pkl');d=pd.read_csv('rel/d.csv')[['State name','District name','Population','Sikhs']];d.columns=['s','n','pop','sikh']
z=lambda x:re.sub('[^a-z]','',x.lower());d['s']=d.s.map(z).replace({'nctofdelhi':'delhi','orissa':'odisha','pondicherry':'puducherry'});D['s']=D.state.map(z).replace({'nctofdelhi':'delhi','telangana':'andhrapradesh'})
AL={'lakhimpurkheri':'kheri','sahibzadaajitsinghnagar':'sahibzadaajitsinghnagar','hardwar':'hardwar','bilaspur':'bilaspur'}
o={}
for g,r in D.iterrows():
    if r.s=='delhi':q=d[d.s=='delhi'];o[g]=(q['pop'].sum(),q.sikh.sum());continue
    q=d[d.s==r.s];n=AL.get(z(r.district),z(r.district));k=dict(zip(q.n.map(z),q.index));m=k.get(n)
    if m is None:
        c=difflib.get_close_matches(n,list(k),1,.8);m=k[c[0]] if c and r.s!='meghalaya' else None
    if m is not None and z(d.n[m])!=n:print('fuzzy',r.state,r.district,'->',d.n[m])
    if m is not None:o[g]=(d['pop'][m],d.sikh[m])
D['pop11']=[o.get(g,(np.nan,))[0] for g in D.index];D['sikh_pct']=[100*o[g][1]/o[g][0] if g in o else np.nan for g in D.index]
X=D[(D.state!='Punjab')&D.sikh_pct.notna()];print('matched',D.sikh_pct.notna().sum(),'of',len(D));
for nm,q in(('all outside Punjab',X),('outside Punjab+Haryana',X[X.state!='Haryana'])):print(nm,len(q),'rho sikh%% vs r_us %.2f, vs r_world %.2f'%(stats.spearmanr(q.sikh_pct,q.r_us)[0],stats.spearmanr(q.sikh_pct,q.r_world)[0]))
N=D[(D.state!='Punjab')&(D.state!='Haryana')];K=N[(N.r_us>.6)&(N.r_world>.39)].sort_values('r_us',ascending=False);print(K[['state','district','r_us','r_world','sikh_pct','pop11']].round(2).to_string());rest=N.drop(K.index).sikh_pct.dropna();print('median sikh%% matched %.2f, other %.2f; matched >=1%%: %d of %d; others >=1%%: %d of %d'%(K.sikh_pct.median(),rest.median(),(K.sikh_pct>=1).sum(),K.sikh_pct.notna().sum(),(rest>=1).sum(),len(rest)))
print('Sikh>=1% but not Punjab-like');print(N.drop(K.index)[lambda q:q.sikh_pct>=1].sort_values('sikh_pct',ascending=False)[['state','district','r_us','r_world','sikh_pct']].round(2).to_string())
if 'write' in sys.argv:
    O=os.path.expanduser('~/oss/peoples-research/');sp=lambda s:re.sub(r'(?<=[a-z.])(?=[A-Z])',' ',s).replace('NCTof Delhi','Delhi');t='Indian districts with Punjab-like migration ties';f='345-indian-districts-with-punjab-like-migration-ties.csv'
    F=pd.DataFrame({'District':K.district.map(sp),'State':K.state.map(sp),'r with Punjab across US counties':K.r_us.round(2),'r with Punjab across countries':K.r_world.round(2),'Canada ties vs median district':K.CA,'Share of India US ties (%)':K.us_share.round(2),'Sikh share 2011 (%)':K.sikh_pct.round(1)});F.to_csv(O+'results/'+f,index=False)
    G=D[['state','district','r_us','r_world','us_strength','us_share','CA','GB','IT','AU','sikh_pct']].copy();G['state']=G.state.map(sp);G['district']=G.district.map(sp);G.round(3).to_csv(O+'data/hin/india-district-punjab-match.csv',index=False)
    with open(O+'results/index.csv','a',newline='') as h:csv.writer(h,lineterminator='\n').writerow([f,datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M'),t,' / '.join(F.columns),len(F)])
