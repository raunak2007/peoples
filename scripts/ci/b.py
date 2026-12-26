import json,re,numpy as np
P=json.load(open('pu.json')); c=lambda pre:[k for k in P if re.match(pre,k)]
A='''Oakland/San Leandro|0600111 0600112 0600114 0600123|76 1 0 7 16|Bay
Hayward/Castro Valley|0600115 0600116 0600122|77 4 10 4 4|Bay
Fremont/Newark/Union City|0600117 0600118 0600121|33 11 6 36 15|Bay
Pleasanton/Dublin/Livermore|0600119 0600120|40 1 9 15 35|Bay
San Ramon/Danville|0601305|50 1 7 26 16|Bay
Walnut Creek/Concord|0601311 0601312 0601313|41 2 9 24 24|Bay
Cupertino area|0608507|18 0 30 29 24|Bay
Rest of Santa Clara County|SCC|30 1 20 40 9|Bay
San Mateo County|06081..|60 0 6 17 17|Bay
SF SoMa/Mission|0607510|56 6 6 5 26|Bay
SF rest|0607507 0607508 0607509 0607511 0607512 0607513 0607514|84 1 2 5 8|Bay
West SGV|0603736 0603737 0603738|56 9 9 21 5|LA
Arcadia/San Gabriel|0603717|38 5 11 26 20|LA
Middle SGV|0603710 0603715 0603716|55 8 13 16 7|LA
Pasadena|0603718|34 6 18 37 5|LA
East SGV|0603713 0603714 0603739|24 0 13 50 13|LA
LA Westside|0603728 0603770 0603776|24 10 17 32 17|LA
Irvine/Tustin/Lake Forest|0605921 0605922 0605923 0605924|19 6 23 48 3|LA
N Orange County|0605906 0605907|24 1 31 43 1|LA
Coastal OC|0605914 0605918 0605925|20 15 12 37 16|LA
Chino/Chino Hills|0607119|18 0 7 49 25|LA
Rancho Cucamonga|0607111|29 0 7 40 24|LA
Eastvale|0606514|12 10 15 51 13|LA
San Diego County|06073..|31 5 17 44 4|SD
Sacramento County|06067..|68 1 6 16 10|Sac
Queens|36044..|40 38 4 14 5|NY
Brooklyn|36043..|73 20 0 5 2|NY
Manhattan|36041..|37 20 13 19 11|NY
Staten Island|36045..|71 26 0 3 1|NY
Suffolk NY|36033..|40 19 8 20 13|NY
Westchester|36031..|23 14 18 28 17|NY
Edison area|3400901 3400902 3400903 3400904|28 9 26 36 0|NY
North NJ|34003.. 34006.. 34014.. 34015.. 34004..|29 21 19 28 3|NY
South NJ|34021.. 34020.. 34022.. 34001..|42 19 5 30 4|Phi
Philadelphia|42032..|46 42 0 11 1|Phi
Montgomery PA|42031..|24 23 11 32 11|Phi
Pittsburgh|42017.. 42018..|17 12 25 46 0|Pit
Boston|25008..|56 1 12 22 9|Bos
Quincy|2500903|69 24 1 4 3|Bos
Braintree etc|2500904|76 8 0 9 7|Bos
Needham/Wellesley|2500901|25 6 31 32 6|Bos
Brookline|2500902|29 5 16 34 15|Bos
Malden/Medford|2500609|60 6 10 13 11|Bos
Newton/Waltham|2500613|28 6 21 35 10|Bos
Lexington/Burlington|2500607|26 8 19 30 18|Bos
Acton/Westford|2500604|23 3 30 40 4|Bos
Arlington/Belmont|2500612|21 3 18 34 24|Bos
Cambridge|2500611|17 1 25 34 23|Bos
Framingham|2500606|17 0 28 40 14|Bos
Somerville/Everett|2500610|28 0 9 31 32|Bos
Montgomery MD|24010..|23 7 6 35 29|DC
Howard MD|24009..|37 8 16 24 15|DC
Fairfax VA|51059.. 51600.. 51610..|26 2 12 29 30|DC
Collin TX|48019..|24 6 20 32 18|TX
Harris TX|48046..|35 4 15 26 21|TX
Sugar Land|4804902|28 5 11 34 24|TX
Katy side|4804904 4804906|12 5 18 44 21|TX
Missouri City|4804901|27 4 9 47 14|TX
Austin|48053..|29 1 18 30 22|TX
Cook IL|17031..|51 6 8 18 17|Chi
DuPage IL|17043..|24 2 15 29 29|Chi
Lake IL|17097..|17 1 25 45 12|Chi
Bellevue|5323304|27 2 22 30 18|Sea
Redmond/Kirkland|5323303|21 2 20 37 20|Sea
Sammamish/Issaquah|5323305|15 2 19 42 23|Sea
Seattle SE|5323313|77 0 1 5 17|Sea
Seattle central|5323314 5323315|24 0 17 33 26|Sea
Seattle north|5323316 5323317 5323318|22 3 22 33 19|Sea
Shoreline|5323301|40 2 18 27 13|Sea
Renton|5323310|64 0 6 7 23|Sea
Bothell/Mill Creek|5326103|30 4 18 36 12|Sea
Chandler/Gilbert|0400107 0400108|29 2 15 27 27|Phx
Las Vegas|32004..|42 2 9 24 22|LV
Portland|41051..|70 0 4 2 24|Por
Detroit suburbs|26125..|45 0 21 18 15|Det
Ann Arbor|26161..|14 4 31 36 14|Det
Raleigh|37183..|21 13 14 31 22|Ral
Hennepin MN|27053..|24 12 11 27 26|Min
Columbus|39049..|25 11 20 25 19|Col
St. Louis County|29189..|24 10 18 40 9|StL'''.split('\n')
R=[]
for l in A:
    n,p,s,m=l.split('|'); ks=[k for k in P if k[:5]=='06085' and k!='0608507'] if p=='SCC' else sorted({k for q in p.split() for k in c(q+'$')})
    if not ks: print('NO PUMA',n); continue
    w=np.array([P[k][1] for k in ks],float); i=np.array([100*P[k][2]/P[k][3] for k in ks]); s=np.array(s.split(),float); R.append((n,m,w.sum(),(w*i).sum()/w.sum(),s/s.sum(),sum(P[k][2] for k in ks)/w.sum(),len(ks)))
O=['Guangdong/HK','Fujian','Shanghai area','North','Inland']; W=np.array([r[2] for r in R]);I=np.array([r[3] for r in R]);S=np.array([r[4] for r in R]); M=np.array([r[1] for r in R])
import pandas as pd,glob
KS=[]
for l in A:
    n,p,s,m=l.split('|'); KS.append([k for k in P if k[:5]=='06085' and k!='0608507'] if p=='SCC' else sorted({k for q in p.split() for k in c(q+'$')}))
d=pd.concat([pd.read_pickle(f) for f in glob.glob('../w/st/*.pkl')]); d['k']=d.STATE.astype(int).astype(str).str.zfill(2)+d.PUMA.astype(int).astype(str).str.zfill(5)
ar={k:i for i,ks in enumerate(KS) if ks for k in ks}; d['a']=d.k.map(ar); d=d.dropna(subset='a'); d['a']=d.a.astype(int)
I={i:sum(P[k][1]*100*P[k][2]/P[k][3] for k in ks)/sum(P[k][1] for k in ks) for i,ks in enumerate(KS) if ks}; d['i']=d.a.map(I)
sh={i:np.array(l.split('|')[2].split(),float)/sum(map(float,l.split('|')[2].split())) for i,l in enumerate(A)}
for z in (None,'Bay','NY','LA','Sea','TX'):
    e=d if z is None else d[d.a.map(lambda i:A[i].split('|')[3]==z)]
    o={}
    for n,p in(('Taiwan',240),('HK',209),('Mainland',207)):
        q=e[e.POBP==p]; o[n]=((q.PWGTP*q.i).sum()/q.PWGTP.sum(),100*(q.PWGTP*(q.i>=10)).sum()/q.PWGTP.sum())
    q=e[e.POBP==207].groupby('a').PWGTP.sum()
    for j,n in enumerate(['GD','FJ','SH','North','Inland']):
        w=np.array([q[a]*sh[a][j] for a in q.index]); v=np.array([I[a] for a in q.index]); o[n]=((w*v).sum()/w.sum(),100*(w*(v>=10)).sum()/w.sum())
    print(z,{k:(round(a,1),round(b)) for k,(a,b) in o.items()})
