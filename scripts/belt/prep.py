import numpy as np,pandas as pd
R=[f'PWGTP{i}' for i in range(1,81)];W=['PWGTP']+R
LN={1350:'Hindi',1730:'Telugu',1450:'Gujarati',1765:'Tamil',1420:'Punjabi',1750:'Malayalam',1440:'Marathi',1737:'Kannada',1380:'Bengali',1360:'Urdu'}
d=pd.read_pickle('ind.pkl')
for c in d.columns:
    if c!='SERIALNO':d[c]=pd.to_numeric(d[c],errors='coerce')
d=d[d.POBP==210].copy();d['lang']=d.LANP.map(LN).fillna('Other');d.loc[d.LANX==2,'lang']='English only'
d['yr']=d.SERIALNO.str[:4].astype(int);d['yrs']=d.yr-d.YOEP;d['a']=d.ADJINC/1e6
d['earn']=d.PERNP*d.a;d['ba']=(d.SCHL>=21)*100.;d['grad']=(d.SCHL>=22)*100.;d['emp']=d.ESR.isin([1,2,4,5])*100.
d['tech']=d.OCCP.between(1005,1240)*100.;d['engvw']=np.where(d.LANX==1,(d.ENG==1)*100.,100.);d['cit']=(d.CIT==4)*100.;d['pov']=np.where(d.POVPIP.notna(),(d.POVPIP<100)*100.,np.nan);d['male']=(d.SEX==1)*100.
A=d[d.AGEP.between(25,64)].copy();A['ft']=(A.WKHP>=35)&(A.PERNP>0)&A.ESR.isin([1,2,4,5])
POP=dict(zip([2,32,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,33,34,35,36],[49.58,35.0,1.38,31.21,104.1,1.06,25.55,.34,.24,1.46,60.44,25.35,6.86,12.54,32.99,61.1,33.41,.06,72.63,112.37,2.86,2.97,1.1,1.98,16.79,41.97,1.25,27.74,68.55,.61,72.15,3.67,199.81,10.09,91.28]));POP[1]=.38
g=pd.read_csv('ind2.csv');NM={int(a[4:-2]):b for a,b in zip(g.gid1,g.name1) if a.startswith('IND')};NM[14]='JammuandKashmir'
BELT=[34,5,19,29,12,25,35,13,15,7,6]
