import pandas as pd,numpy as np
G='data/raw/sci/'
c=pd.read_csv(G+'country.csv',keep_default_na=False);b=c[(c.user_country=='BD')&(c.friend_country!='BD')].set_index('friend_country').scaled_sci
pop=dict(US=340,GB=68,CA=40,AU=27,NZ=5.2,DE=84,FR=66,IT=59,ES=48,NL=18,IE=5.3,SE=10.5,CH=9,PT=10.5,PL=37,RO=19,GR=10.4,CY=1.3,MT=.55,FI=5.6,DK=6,BE=11.7,AT=9,AE=10.5,SA=34,QA=3,KW=4.9,OM=5,BH=1.5,JO=11,LB=5.7,IQ=45,EG=112,LY=7,TR=85,SG=6,MY=35,TH=66,ID=280,VN=100,HK=7.5,JP=124,KR=52,TW=23,LK=22,MV=.5,IN=1430,NP=30,BT=.8,MM=54,KH=17,PH=115,PK=245,BN=.45,ZA=63,KE=55,MU=1.3,HU=9.6,RU=144,BR=212,UZ=36)
D=pd.DataFrame({'sci':b});D['pop']=D.index.map(pop);D=D.dropna();D['vol']=D.sci*D['pop'];D['vol']*=100/D.vol['US']
if __name__=='__main__':
    print(c[(c.user_country=='BD')].scaled_sci.max(),sorted(set(c.friend_country))[:3]);print(D.sort_values('vol',ascending=False).round(1).head(45).to_string())
    u=pd.read_csv(G+'gadm1_to_country.csv',keep_default_na=False)
    x=u[(u.friend_country=='BD')&u.user_country.isin(['US','GB','CA','IT','AU','SA','MY','JP'])];print(x.sort_values('scaled_sci',ascending=False).groupby('user_country').head(6)[['user_country','user_region','scaled_sci']].to_string(index=False))
