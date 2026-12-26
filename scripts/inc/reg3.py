import sys,os,json,zipfile,re,numpy as np,pandas as pd
src=open('rank.py').read().split('\nG=[]')[0]; exec(src)
os.chdir('../pb'); sys.path.insert(0,'.'); import fit2 as F
nz=lambda s:re.sub('[^a-z]','',s.lower()); z=zipfile.ZipFile('g41_USA.zip'); U={}
FP={r['STATEFP']:0 for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig'))}
SN='AL01 AK02 AZ04 AR05 CA06 CO08 CT09 DE10 DC11 FL12 GA13 HI15 ID16 IL17 IN18 IA19 KS20 KY21 LA22 ME23 MD24 MA25 MI26 MN27 MS28 MO29 MT30 NE31 NV32 NH33 NJ34 NM35 NY36 NC37 ND38 OH39 OK40 OR41 PA42 RI44 SC45 SD46 TN47 TX48 UT49 VT50 VA51 WA53 WV54 WI55 WY56'.split(); full='Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware DistrictofColumbia Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada NewHampshire NewJersey NewMexico NewYork NorthCarolina NorthDakota Ohio Oklahoma Oregon Pennsylvania RhodeIsland SouthCarolina SouthDakota Tennessee Texas Utah Vermont Virginia Washington WestVirginia Wisconsin Wyoming'.split(); st={nz(a):b[2:] for a,b in zip(full,SN)}
for f in json.loads(z.read(z.namelist()[0]))['features']: p=f['properties']; U[(st[nz(p['NAME_1'])],nz(p['NAME_2']))]=p['GID_2']
c2g={}
for c,n in nm.items():
    k=(c[:2],nz(re.sub(r' (County|Parish|city|Borough|Municipality)$','',n))); 
    if k in U: c2g[c]=U[k]
os.chdir('../inc'); json.dump(c2g,open('c2g.json','w')); print('counties matched',len(c2g),len(nm))
m=ind&(d.POBP==210)&(d.LANP==1420)&d.c.notna(); R=[]
for c,ix in d[m].groupby('c').groups.items():
    ix=np.asarray(ix)
    if len(ix)<12 or c not in c2g or ('US',c2g[c]) not in F.S: continue
    s,raw,dec,_,_=F.est(('US',c2g[c])); a=med(ix); loc=med(d.index[d.c==c].to_numpy())[0]; R.append((nm[c]+c[:2],len(ix),a[0],loc,*dec,c))
T=pd.DataFrame(R,columns='county n med loc Majha Malwa Doaba c'.split()); print(len(T),T.n.sum()); print(T.sort_values('n',ascending=False).round().head(30).to_string())
ww=np.sqrt(T.n.to_numpy(float)); W=T.n.to_numpy(float)
def cor(x,y,w): x=x-np.average(x,weights=w);y=y-np.average(y,weights=w); return (w*x*y).sum()/np.sqrt((w*x*x).sum()*(w*y*y).sum())
def part(x,y,z,w): 
    f=lambda v:v-np.polyval(np.polyfit(z,v,1,w=np.sqrt(w)),z); return cor(f(x),f(y),w)
g=np.random.default_rng(0); lm=np.log(T.med.to_numpy()); ll=np.log(T['loc'].to_numpy())
for r in('Malwa','Doaba','Majha'):
    x=T[r].to_numpy(); B=[];P=[]
    for _ in range(2000):
        q=g.choice(len(T),len(T)); B.append(cor(x[q],lm[q],W[q])); P.append(part(x[q],lm[q],ll[q],W[q]))
    print(r,'corr w/ income %.2f'%cor(x,lm,W),np.percentile(B,[5,95]).round(2),'| controlling local income %.2f'%part(x,lm,ll,W),np.percentile(P,[5,95]).round(2))
ca=T.c.str[:2]=='06'; print('CA only',[round(cor(T[r][ca].to_numpy(),lm[ca],W[ca]),2) for r in('Malwa','Doaba','Majha')],'non-CA',[round(cor(T[r][~ca].to_numpy(),lm[~ca],W[~ca]),2) for r in('Malwa','Doaba','Majha')])
sh={c:v for c,v in zip(T.c,T[['Majha','Malwa','Doaba']].to_numpy()/100)}; ix=d.index[m&d.c.isin(list(sh))].to_numpy(); S=np.array([sh[c] for c in d.c[ix]])
x=inc[ix];o=np.argsort(x)
for j,r in enumerate(('Majha','Malwa','Doaba')): v=(w[ix]*S[:,j])[o]; print('area-weighted median',r,round(x[o][np.searchsorted(v.cumsum(),v.sum()/2)]))
T.to_pickle('T.pkl')
