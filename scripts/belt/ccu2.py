import io,contextlib,os,re,csv,datetime,pandas as pd
with contextlib.redirect_stdout(io.StringIO()):
    from ccu import D
O=os.path.expanduser('~/oss/peoples-research/');new=[]
def w(n,t,F):
    f=f"{n}-{re.sub('[^a-z0-9]+','-',t.lower()).strip('-')}.csv";F.to_csv(O+'results/'+f,index=False);new.append([f,datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M'),t,' / '.join(F.columns),len(F)])
d=pd.read_parquet('dgca/fact_intl_citypair_quarterly.parquet');d=d[d.direction_key.isin([1,2])].copy()
d['i']=d.origin_key.where(d.direction_key==2,d.dest_key);d['x']=d.dest_key.where(d.direction_key==2,d.origin_key)
q=sorted(d.period_key.unique())[-4:];assert q==[202507,202510,202604,202607]
T=d[d.period_key.isin(q)].pivot_table(index='x',columns='i',values='pax',aggfunc='sum').fillna(0);pk=d[d.i=='kolkata'].groupby(['x','period_key']).pax.sum().groupby('x').max()
P=['lucknow','ahmedabad','hyderabad','bengaluru','chennai','kochi'];C={'jeddah':'SA','riyadh':'SA','muscat':'OM','hong_kong':'HK','london':'GB','chittagong':'BD','kuwait':'KW'};V=dict(jeddah='Strong',riyadh='Strong',muscat='Strong',hong_kong='Good',london='Possible at 3 to 4 a week',chittagong='Wait for Dhaka traffic to recover',kuwait='Unproven')
rows=[]
for x,c in C.items():
    t=D.wb_vol[c] if c!='HK' else None
    rows.append([x.replace('_',' ').title(),V[x],'' if t is None else round(t),int(pk.get(x,0))]+[int(T.loc[x,p]) if x in T.index else 0 for p in P])
w(346,'Possible new nonstop routes from Kolkata',pd.DataFrame(rows,columns=['Route','View','West Bengal ties to country (US = 100)','Kolkata best past quarter (passengers)']+[p.title()+' passengers a year' for p in P]))
N=dict(BD='Bangladesh',SA='Saudi Arabia',ID='Indonesia',AE='UAE',US='United States',NP='Nepal',GB='United Kingdom',OM='Oman',MY='Malaysia',KW='Kuwait',JP='Japan',PH='Philippines',CA='Canada',DE='Germany',QA='Qatar',LK='Sri Lanka',AU='Australia',SG='Singapore',IT='Italy',FR='France',BH='Bahrain',TH='Thailand',TR='Turkey',KR='South Korea',NL='Netherlands',VN='Vietnam',BT='Bhutan',IE='Ireland',NZ='New Zealand',MM='Myanmar')
F=D[D.index.isin(N)].sort_values('wb_vol',ascending=False);w(347,'West Bengal Facebook ties by country',pd.DataFrame({'Country':[N[i] for i in F.index],'Estimated ties (US = 100)':F.wb_vol.round(1),'Ties per resident (index)':F.wb_sci.round(0).astype(int),'Ties per resident vs all India':F.wb_lean}))
A=d[(d.i=='kolkata')&(d.period_key>=202407)].pivot_table(index='x',columns='period_key',values='pax',aggfunc='sum').fillna(0).astype(int);A=A[A.max(axis=1)>1000].sort_values(202607,ascending=False)
A.columns=[f"{str(c)[:4]} Q{(int(str(c)[4:])+2)//3}" for c in A.columns];A.insert(0,'Destination',[x.replace('_',' ').title() for x in A.index]);w(348,'Kolkata international passengers by route and quarter',A)
with open(O+'results/index.csv','a',newline='') as h:csv.writer(h,lineterminator='\n').writerows(new)
