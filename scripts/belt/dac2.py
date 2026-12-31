import os,re,csv,sys,json,zipfile,datetime,pandas as pd
from dac import D,G
u=pd.read_csv(G+'gadm1_to_country.csv',keep_default_na=False);b=u[u.friend_country=='BD'].set_index('user_region').scaled_sci
IT={'Abruzzo':1.27,'Apulia':3.9,'Basilicata':.53,'Calabria':1.84,'Campania':5.6,'Emilia-Romagna':4.45,'Friuli-Venezia Giulia':1.19,'Lazio':5.7,'Liguria':1.5,'Lombardy':10.0,'Marche':1.48,'Molise':.29,'Piedmont':4.25,'Sardinia':1.57,'Sicily':4.8,'Tuscany':3.66,'Trentino-Alto Adige':1.08,'Umbria':.85,'Aosta Valley':.12,'Veneto':4.85}
I=pd.DataFrame({'region':list(IT),'pop':list(IT.values()),'sci':[b.get(f'ITA.{i}_1') for i in range(1,21)]});I['share']=100*I['pop']*I.sci/(I['pop']*I.sci).sum()
N='Lombardy Veneto Emilia-Romagna Piedmont Liguria'.split()+['Friuli-Venezia Giulia','Trentino-Alto Adige','Aosta Valley'];print(I.sort_values('share',ascending=False).round(1).head(9).to_string());print('north share',I[I.region.isin(N)].share.sum().round(1))
z=zipfile.ZipFile(G+'all_region_to_country.zip');c=pd.read_csv(z.open('us_counties_to_country.csv'),dtype=str,keep_default_na=False);c=c[c.friend_country=='BD'].set_index('user_region').scaled_sci.astype(float)
p=pd.read_csv('b01003.dat',sep='|',dtype=str);e=[x for x in p.columns if x.endswith('E001')][0];p=p[p.GEO_ID.str.startswith('0500000US')];p=pd.Series(p[e].astype(float).values,index=p.GEO_ID.str[-5:]);v=(c*p).dropna();cb=pd.read_csv('../us/cbsa.csv',dtype=str).set_index('f').t;M=(100*v/v.sum()).groupby(v.index.map(cb)).sum().sort_values(ascending=False);print(M.head(6).round(1).to_string())
# average weekly nonstop departures from Dhaka, schedule dated Oct 12 2026 (gcpromap.com)
F=dict(MY=46,AE=45.9+37.3+16,SA=30+25.5+8+6.8,TH=28,QA=26.5,SG=24.8,KW=24.4,OM=18.9,IN=17.7+15.9+12.1+12+6.3,LK=12.9,NP=9.6,TR=7.4,BH=7,MV=7,HK=4,IT=3,PK=2,EG=1.9,JP=1.1,GB=.5)
D['weekly']=D.index.map(F);D['weekly']=D.weekly.fillna(0)
NM=dict(IN='India',SA='Saudi Arabia',MY='Malaysia',PK='Pakistan',OM='Oman',AE='UAE',ID='Indonesia',QA='Qatar',KW='Kuwait',IT='Italy',JP='Japan',US='United States',SG='Singapore',GB='United Kingdom',KR='South Korea',BH='Bahrain',IQ='Iraq',EG='Egypt',FR='France',CA='Canada',ZA='South Africa',MV='Maldives',PH='Philippines',AU='Australia',NP='Nepal',DE='Germany',PT='Portugal',ES='Spain',TR='Turkey',LK='Sri Lanka',JO='Jordan',LB='Lebanon',GR='Greece',TH='Thailand',CY='Cyprus')
Q=D[D.index.isin(NM)].sort_values('vol',ascending=False);print(Q.round(1).to_string())
if 'write' in sys.argv:
    O=os.path.expanduser('~/oss/peoples-research/');new=[]
    def w(n,t,F):
        f=f"{n}-{re.sub('[^a-z0-9]+','-',t.lower()).strip('-')}.csv";F.to_csv(O+'results/'+f,index=False);new.append([f,datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M'),t,' / '.join(F.columns),len(F)])
    k=lambda c:round(D.vol[c]);w(349,'Possible new nonstop routes from Dhaka',pd.DataFrame([
     ['Milan or Venice','Strongest new route',k('IT'),'Only Rome has a nonstop at 3 a week','Biman ended Milan in 2012'],
     ['Seoul','Good',k('KR'),'No nonstop to South Korea','Biman targets 2029'],
     ['New York','Strong ties but not allowed yet',k('US'),'No nonstop to the US','Needs FAA Category 1'],
     ['Sydney','Later',k('AU'),'No nonstop to Australia','Biman targets 2029'],
     ['Paris','Weak',k('FR'),'No nonstop to France','Biman ended Paris in 2006']],columns=['Route','View','Bangladesh ties to country (US = 100)','Current service','Status']))
    w(350,'Bangladesh Facebook ties and Dhaka nonstop flights by country',pd.DataFrame({'Country':[NM[i] for i in Q.index],'Estimated ties (US = 100)':Q.vol.round(1),'Ties per resident (index)':Q.sci,'Weekly nonstop departures from Dhaka':Q.weekly.round(1)}))
    w(351,'Italian regions by Facebook ties to Bangladesh',pd.DataFrame({'Region':I.region,'Ties per resident (index)':I.sci,'Share of Italy ties (%)':I.share.round(1)}).sort_values('Share of Italy ties (%)',ascending=False))
    with open(O+'results/index.csv','a',newline='') as h:csv.writer(h,lineterminator='\n').writerows(new)
