import pandas as pd,numpy as np
G='data/raw/sci/';g=pd.read_csv('ind2.csv').set_index('gid')
c=pd.read_csv(G+'gadm2_to_country.csv');c=c[(c.user_country=='IN')&(c.friend_country!='IN')&c.user_region.isin(g.index)]
S=pd.read_csv('g2/in_us_all.csv',header=None,names=['a','b','u','f','s']);k=S[(S.b=='IN')&(S.u==S.f)].set_index('u').s;u=1/k;u=np.minimum(u,u.quantile(.99))
c['u']=c.user_region.map(u);c=c[c.u.notna()];c['m']=c.scaled_sci*c.u;c['st']=c.user_region.map(g.name1);c['d']=c.user_region.map(g.name)
print(sorted(c[c.st=='WestBengal'].d.unique()))
# rough population (m) to turn relative ties into volume
pop=dict(US=340,GB=68,CA=40,AU=27,NZ=5.2,DE=84,FR=66,IT=59,ES=48,NL=18,IE=5.3,SE=10.5,CH=9,PT=10.5,PL=37,AE=10.5,SA=34,QA=3,KW=4.9,OM=5,BH=1.5,SG=6,MY=35,TH=66,ID=280,VN=100,HK=7.5,JP=124,KR=52,TW=23,LK=22,MV=.5,BD=172,NP=30,BT=.8,MM=54,KH=17,PH=115,TR=85,EG=112,KE=55,ZA=63,JO=11,IL=9.5,IQ=45,LB=5.7,MU=1.3,FI=5.6,AT=9,BE=11.7,RU=144,UZ=36,KZ=20,GE=3.7,AZ=10)
W=c[c.st=='WestBengal'];core=W[W.d.isin(['Kolkata','North24Parganas','South24Parganas','Haora','Hugli'])]
E=c[c.st.isin(['WestBengal','Jharkhand','Odisha','Bihar','Assam','Tripura','Meghalaya','Mizoram','Manipur','Nagaland','ArunachalPradesh','Sikkim'])]
def r(x):return x.groupby('friend_country').m.sum()/x.drop_duplicates('user_region').u.sum()
A=r(c);D=pd.DataFrame({'wb_sci':r(W),'core_sci':r(core),'east_sci':r(E),'india_sci':A});D['pop']=D.index.map(pop);D=D[D['pop'].notna()]
for n in('wb','core','east'):D[n+'_vol']=D[n+'_sci']*D['pop'];
D['wb_vol']*=100/D.wb_vol['US'];D['core_vol']*=100/D.core_vol['US'];D['east_vol']*=100/D.east_vol['US'];D['core_lean']=(D.core_sci/D.india_sci).round(2);D['wb_lean']=(D.wb_sci/D.india_sci).round(2)
print(D.sort_values('core_vol',ascending=False).round(1).head(45).to_string())
