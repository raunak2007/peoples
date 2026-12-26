import json,csv,glob,sys,re,numpy as np
from collections import defaultdict,Counter
F=dict(ca='06',tx='48',ny='36',nj='34',hi='15',nv='32',wa='53',il='17',ak='02',va='51',az='04',co='08',nm='35',ga='13',nc='37'); F['or']='41'
pc=defaultdict(Counter)
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
nm=json.load(open('../reddy/den.json'))['name']; L=defaultdict(Counter); Lm=Counter(); M=defaultdict(list)
for s,fp in F.items():
    d=json.load(open(f'x_{s}.json'))
    def co(p):
        p=fp+p.zfill(5); c,k=pc[p].most_common(1)[0]; return c if k/sum(pc[p].values())>.7 else 'x'
    for v in d['F']: 
        for c in(co(v[0]),s): L[c][v[3].lstrip('0')]+=int(v[1]); Lm[c]+=1
    for v in d['M']: M[co(v[0])].append((int(v[1]),v[4],v[5],int(v[7] or 0),int(v[8] or 0),int(v[9])))
print('LANG county n  Tagalog/Filipino Ilocano Cebuano Other PH')
for c in sorted(L,key=lambda c:-sum(L[c].values())):
    t=sum(L[c].values())
    if Lm[c]>=150 or c in('02150',): print(nm.get(c,c),Lm[c],t,*[round(100*x/t,1) for x in(L[c]['2910']+L[c]['2920'],L[c]['3150'],L[c]['2950'],L[c]['3190'])])
# race
src=open('../mex/fx.py').read().replace('mex/agg.json','mex/agg_w2.json').split("sys.path.insert")[0]; exec(src)
import zipfile
z=zipfile.ZipFile('../pb/g41_USA.zip'); sn={}; 
k=lambda s:re.sub('[^a-z]','',s.lower())
G={(k(p['properties']['NAME_1']),k(p['properties']['NAME_2'])):p['properties']['GID_2'] for p in json.loads(z.read(z.namelist()[0]))['features']}
SN=dict(ca='california',tx='texas',ny='newyork',nj='newjersey',nv='nevada',wa='washington',il='illinois',va='virginia',az='arizona',co='colorado',nm='newmexico',ga='georgia',nc='northcarolina'); SN['or']='oregon'; ST={F[a]:b for a,b in SN.items()}
Nn=[k(x) for x in nm_] if 0 else [k(N[i]) for i in ids]
grp=lambda names:[Nn.index(k(x)) for x in names.split()]
NO=grp('BajaCalifornia BajaCaliforniaSur Sonora Chihuahua Coahuila NuevoLeón Tamaulipas Sinaloa Durango'); WE=grp('Jalisco Michoacán Guanajuato Zacatecas Aguascalientes Colima Nayarit SanLuisPotosí'); SO=grp('Guerrero Oaxaca Chiapas Puebla Veracruz Tlaxcala Morelos Hidalgo Tabasco Campeche Yucatán QuintanaRoo')
R=[]
for c,v in M.items():
    if c=='x' or c[:2] not in ST or len(v)<120: continue
    g=G.get((ST[c[:2]],k(nm[c].replace(' County',''))))
    if g not in A: print('nogeo',nm[c]); continue
    y=np.array([A[g].get(i,0) for i in ids]); r=np.random.default_rng(0); b=np.mean([fit(y,r,0) for _ in range(8)],0)
    w=np.array([x[0] for x in v]); f=lambda t:100*np.average([t(x) for x in v],weights=w)
    R.append((c,len(v),f(lambda x:x[1]=='1'),f(lambda x:x[2]=='1'),f(lambda x:x[1]=='8'),b[NO].sum(),b[WE].sum(),b[SO].sum(),f(lambda x:x[4]>=16)/1,f(lambda x:x[3]>=2000),np.average([x[5] for x in v],weights=w),f(lambda x:x[1]=='9')))
R=[r for r in R]; X=np.array([r[1:] for r in R],float); w=np.sqrt(X[:,0]); s=np.array([r[0][:2] for r in R]); print('counties',len(R),'mean white alone',np.average(X[:,1],weights=X[:,0]))
def wc(a,b,W): a=a-np.average(a,weights=W); b=b-np.average(b,weights=W); return (W*a*b).sum()/((W*a*a).sum()*(W*b*b).sum())**.5
def dm(a,W): return a-np.array([np.average(a[s==t],weights=W[s==t]) for t in s])
W=w
for n,i in(('white alone',1),('any AIAN',2),('other alone',3),('two+',10)):
    for m,j in(('north',4),('west-central',5),('south/central',6)):
        print(n,'vs',m,'corr all %.2f'%wc(X[:,i],X[:,j],W),'within-state %.2f'%wc(dm(X[:,i],W),dm(X[:,j],W),W))
def reg(cols,fe,y=1,mask=None):
    m=np.ones(len(X),bool) if mask is None else mask; D=[X[m][:,j] for j in cols]+([ (s[m]==t)*1. for t in sorted(set(s[m]))] if fe else [np.ones(m.sum())]); D=np.array(D).T; ww=np.sqrt(W[m]); b=np.linalg.lstsq(D*ww[:,None],X[m][:,y]*ww,rcond=None)[0]; e=(X[m][:,y]-D@b)*ww; H=np.linalg.pinv((D*ww[:,None]).T@(D*ww[:,None])); V=H@((D*(ww*e)[:,None]).T@(D*(ww*e)[:,None]))@H; return b[0],V[0,0]**.5
nb=~np.isin([r[0] for r in R],['06073','06025','48141','48215','48061','48479','48323','48427','04019','04027','04023','35013'])
print('pts white per 10pts north: raw %.1f se %.1f'%tuple(10*q for q in reg([4],0)),'| stateFE %.1f se %.1f'%tuple(10*q for q in reg([4],1)),'| FE+educ,arrival,age %.1f se %.1f'%tuple(10*q for q in reg([4,7,8,9],1)),'| no border, FE+ctl %.1f se %.1f'%tuple(10*q for q in reg([4,7,8,9],1,1,nb)))
print('AIAN per 10pts south: raw %.1f se %.1f'%tuple(10*q for q in reg([6],0,2)),'FE+ctl %.1f se %.1f'%tuple(10*q for q in reg([6,7,8,9],1,2)))
q=np.argsort(X[:,4]); 
for nme,idx in zip(('low N','mid','high N'),np.array_split(q,3)): print(nme,*[round(np.average(X[idx][:,j],weights=X[idx][:,0]),1) for j in(4,1,2,3,10)])
for t in sorted(set(s)): m=s==t; print(ST[t],m.sum(),'white %.0f north %.0f'%(np.average(X[m][:,1],weights=X[m][:,0]),np.average(X[m][:,4],weights=X[m][:,0])),'corr %.2f'%(wc(X[m][:,1],X[m][:,4],W[m]) if m.sum()>4 else 9))
for r in R:
    if r[0] in('06073','06037','06059','06019','06053','17031','36081','36047','36005','48113','48201','48029','48141','48215','04013','08031','13135','06085','48453','06065'): print(nm[r[0]],r[0],r[1],[round(x) for x in r[2:8]])
