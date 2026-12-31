import pandas as pd,re,csv,os,datetime,shutil,gzip
O=os.path.expanduser('~/oss/peoples-research/');R=pd.read_pickle('cty.pkl')
sp=lambda s:re.sub(r'(?<=[a-z.])(?=[A-Z])',' ',s).replace('Districtof Columbia','District of Columbia').replace("Prince George's","Prince George's")
R['county']=R.county.map(sp);R['state']=R.state.map(sp);R=R[R.population.notna()]
B=R[(R.indian_residents>=5000)|(R.state=='Connecticut')&(R.population>8e5)]
new=[];now=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')
def w(n,t,D):
    f=f"{n}-{re.sub('[^a-z0-9]+','-',t.lower()).strip('-')}.csv";D.to_csv(O+'results/'+f,index=False);new.append([f,now,t,' / '.join(D.columns),len(D)])
for n,k,l in((336,'up','Uttar Pradesh'),(337,'mp','Madhya Pradesh'),(338,'haryana','Haryana')):
    b=B.sort_values(k+'_total',ascending=False).head(50)
    w(n,f'Counties by Facebook ties to {l}',pd.DataFrame({'Rank':range(1,51),'County':b.county,'State':b.state,'Indian residents':b.indian_residents.map(lambda v:'' if pd.isna(v) else f'{v:.0f}'),'Share of US ties (%)':b[k+'_total'].round(1),'Ties per resident (index)':b[k+'_ties'].round(0).astype(int),'Share of county ties to India (%)':b[k+'_pct'].round(1),'Lean vs average':b[k+'_lean'].round(2)}))
c=pd.read_csv('data/raw/sci/gadm1_to_country.csv');from prep import POP,NM,BELT
c=c[(c.user_country=='IN')&(c.friend_country=='US')].copy();c['i']=c.user_region.str[4:-2].astype(int);c['m']=c.scaled_sci*c.i.map(POP);b=c[c.i.isin(BELT)].sort_values('m',ascending=False)
w(339,'Hindi belt states by Facebook ties to the US',pd.DataFrame({'State':[sp(NM[i]).replace('NCTof Delhi','Delhi') for i in b.i],'Ties per resident (index)':b.scaled_sci,'Share of all India ties (%)':(100*b.m/c.m.sum()).round(1),'Share of Hindi belt ties (%)':(100*b.m/b.m.sum()).round(1),'Share of India population 2011 (%)':(100*b.i.map(POP)/sum(POP.values())).round(1)}))
L=[l for l in open('a1.txt')];rows=[]
for l in L[2:13]:
    p=l.rsplit(None,12);p=[p[0].strip()]+p[1:];rows.append(p)
D=pd.DataFrame(rows,columns=['Home language','Sample','People (thousands)','Median full-time earnings','Bachelors or higher (%)','Graduate degree (%)','Computer jobs (%)','Speaks English very well (%)','Employed (%)','US citizen (%)','In poverty (%)','Average age','Years in the US'])
w(340,'India-born adults 25 to 64 by home language',D)
q=[l.split() for l in open('a3.txt') if re.match(r'\s*(lnearn|male|yrs|emp|AGEP|cit|pov|ba|tech|grad|engvw)\s',l)];N=dict(lnearn='Full-time earnings (log)',male='Male',yrs='Years in the US',emp='Employed',AGEP='Age',cit='US citizen',pov='In poverty',ba='Bachelors or higher',tech='Computer jobs',grad='Graduate degree',engvw='Speaks English very well')
w(341,'Hindi belt ties and Hindi speaker traits across 27 states',pd.DataFrame([[N[x[0]]]+x[1:] for x in q],columns=['Trait','r','p','Spearman','r for gap with other Indians','p for gap']))
F=R[['fips','county','state','population','indian_residents']+[k+s for k in('up','mp','haryana','punjab') for s in('_ties','_total','_pct','_lean')]].sort_values('fips').round(3);F.to_csv(O+'data/hin/us-county-ties.csv',index=False)
with open(O+'results/index.csv','a',newline='') as f:csv.writer(f,lineterminator='\n').writerows(new)
os.makedirs(O+'scripts/belt',exist_ok=True)
for a in('get.py','prep.py','a1.py','a2.py','a3.py','a4.py','a5.py','cty.py','shapefile_names.py','out.py'):shutil.copy(a,O+'scripts/belt/'+a)
