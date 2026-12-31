import json,zipfile,re,unicodedata,numpy as np,pandas as pd
def props(f):
    z=zipfile.ZipFile(f);return [x['properties'] for x in json.loads(z.read(z.namelist()[0]))['features']]
I={p['GID_2']:(p['NAME_1'],p['NAME_2']) for p in props('gadm/ind2.zip')};Up=props('gadm/usa2.zip')
S=pd.read_csv('g2/in_us_all.csv',header=None,names=['a','b','u','f','s'])
k=S[(S.b=='IN')&(S.u==S.f)].set_index('u').s;k=k[k.index.isin(I)]
u=1/k;u=np.minimum(u,u.quantile(.99))   # Facebook users per district, up to a constant (same proxy as scripts/hin/m.py)
E=S[(S.b=='US')&S.u.isin(k.index)]
M=E.pivot_table(index='f',columns='u',values='s').fillna(0);w=u[M.columns].to_numpy();T=M*w;st=np.array([I[c][0] for c in M.columns])
print('districts',len(k),'counties',len(M))
# names -> fips and census counts
ST=dict(l.split(':') for l in 'Alabama:01,Alaska:02,Arizona:04,Arkansas:05,California:06,Colorado:08,Connecticut:09,Delaware:10,DistrictofColumbia:11,Florida:12,Georgia:13,Hawaii:15,Idaho:16,Illinois:17,Indiana:18,Iowa:19,Kansas:20,Kentucky:21,Louisiana:22,Maine:23,Maryland:24,Massachusetts:25,Michigan:26,Minnesota:27,Mississippi:28,Missouri:29,Montana:30,Nebraska:31,Nevada:32,NewHampshire:33,NewJersey:34,NewMexico:35,NewYork:36,NorthCarolina:37,NorthDakota:38,Ohio:39,Oklahoma:40,Oregon:41,Pennsylvania:42,RhodeIsland:44,SouthCarolina:45,SouthDakota:46,Tennessee:47,Texas:48,Utah:49,Vermont:50,Virginia:51,Washington:53,WestVirginia:54,Wisconsin:55,Wyoming:56'.split(','))
import shapefile_names as SN
C=SN.counties()
b=pd.read_csv('b02018.dat',sep='|',dtype=str,usecols=['GEO_ID','B02018_E021']);b=b[b.GEO_ID.str.startswith('0500000US')];ind=dict(zip(b.GEO_ID.str[-5:],b['B02018_E021'].astype(float)))
b=pd.read_csv('b01003.dat',sep='|',dtype=str);c1=[c for c in b.columns if c.endswith('E001')][0];b=b[b.GEO_ID.str.startswith('0500000US')];pop=dict(zip(b.GEO_ID.str[-5:],b[c1].astype(float)))
nz=lambda s:re.sub('[^a-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower())
R=[]
for p in Up:
    g=p['GID_2']
    if g not in M.index:continue
    s=ST.get(p['NAME_1']);n=nz(p['NAME_2']);f=C.get((s,n)) or C.get((s,n.replace('saint','st'))) or C.get((s,n.replace('city','')));R.append((g,p['NAME_2'],p['NAME_1'],p.get('TYPE_2'),f))
R=pd.DataFrame(R,columns=['gid','county','state','type','fips']).drop_duplicates('gid').set_index('gid')
R['indian_residents']=R.fips.map(ind);R['population']=R.fips.map(pop)
