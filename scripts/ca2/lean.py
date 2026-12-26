import sys; sys.path.insert(0,'../hin'); import os; H=os.getcwd(); os.chdir('../hin'); from m import *; os.chdir(H)
names={}
for c in('CAN','GBR','AUS','NZL'):
    z=zipfile.ZipFile(f'../pb/g41_{c}.zip')
    for q in json.loads(z.read(z.namelist()[0]))['features']:
        p=q['properties']; names[p.get('GID_2') or p['GID_1']]=(c,p.get('NAME_2') or p['NAME_1'],p['NAME_1'])
D=defaultdict(dict); CC={}
for l in open('inx.csv'):
    _,c,u,f,s=l.rstrip().split(',')
    if u in ix: D[f][u]=float(s); CC[f]=c
W={}
want={'CAN':'Toronto|Peel|York|Durham|Halton|Waterloo|Ottawa|Middlesex|Essex|GreaterVancouver|FraserValley|Montréal|Halifax|DivisionNo.6|DivisionNo.11','AUS':'Blacktown|Parramatta|Wyndham|Casey|Melton|TheHillsShire|Whittlesea|GreaterDandenong|Dandenong|Brisbane|Stirling|Canning|Monash|Sydney|Melbourne|Hume','GBR':'GreaterLondon|Leicester|Birmingham|Wolverhampton|Coventry|Manchester|Slough|Hertfordshire|MiltonKeynes|Reading|Berkshire|Oxfordshire|Cambridgeshire','NZL':'Auckland|Wellington|Hamilton|Christchurch'}
for f,d in D.items():
    if f in names:
        c,a,b=names[f]
        if a in want.get(c,'').split('|') and (not a.startswith('Division') or (a=='DivisionNo.6' and b=='Alberta') or(a=='DivisionNo.11' and b in('Alberta','Manitoba'))): W[f'{c} {a} {b}']=np.array([d.get(u,0) for u in U])
for c in('AE','SA','OM'): W['~'+c]=np.mean([[D[f].get(u,0) for u in U] for f in D if CC[f]==c],0)
BL={'Delhi area':0,'UttarPradesh':1,'Uttarakhand':1,'Bihar':2,'Jharkhand':2,'MadhyaPradesh':3,'Chhattisgarh':3,'Rajasthan':4,'Haryana':5}; BN=['Delhi','UP','Bihar','MP','Raj','Har']; gg=np.array([BL.get(G[a],-1) for a in g])
ks=[nm[k] for k in Y]+list(W); A=np.array(list(Y.values())+list(W.values())); nu=len(Y); gulf=np.array([k[0]=='~' for k in ks])
ctl=['Punjab','Gujarat','Telugu','TamilNadu','Kerala','Maharashtra','WestBengal']
def res(m):
    dens=lambda s,mm:np.log((A*(uu*mm*s)).sum(1)/(uu*mm*s).sum()+1e-9)
    X=np.array([dens(g==G.index(c),1) for c in ctl]).T; tr=~gulf; X=X-X[tr].mean(0); X=np.c_[np.ones(len(X)),X]; Z=np.array([dens(gg==q,m) for q in range(6)]).T
    M=np.linalg.solve(X[tr].T@X[tr]+.3*np.diag([0]+[1]*7),X[tr].T); R=Z-X@(M@Z[tr]); lev=np.einsum('ij,ji->i',X[tr],M); R[tr]/=(1-lev)[:,None]; return R-R.mean(1,keepdims=True)
r=np.random.default_rng(1); R=res(np.ones(n)); se=np.std([res(r.exponential(1,n)) for _ in range(80)],0)
rl=[]
for _ in range(40):
    h=r.integers(0,2,n)*1.; a,b=res(h+1e-9)[nu:],res(1-h+1e-9)[nu:]; j=~gulf[nu:]; rl.append([np.corrcoef(a[j,q],b[j,q])[0,1] for q in range(6)])
print(BN,'split-half non-US',np.mean(rl,0).round(2))
for i in range(nu,len(ks)): print(f'{ks[i]:<44}',[f'{100*(np.exp(c)-1):+.0f}'+('*' if abs(c)>2*s else '') for c,s in zip(R[i],se[i])])
# Gulf: user-weighted tie density per state relative to India-wide mean
for c in('~AE','~SA','~OM'):
    y=W[c]; al=(y*uu).sum()/uu.sum(); q=sorted(((y*uu*(g==i)).sum()/(uu*(g==i)).sum()/al,G[i],100*(y*uu*(g==i)).sum()/(y*uu).sum()) for i in range(len(G)))[::-1]; print(c,[(b,round(a,2),f'{s:.0f}%') for a,b,s in q])
    o=np.argsort(-y)[:14]; print('  top districts',[f'{NM[U[i]][1]}({NM[U[i]][0][:5]})' for i in o]); hb=[i for i in np.argsort(-y) if gg[i]>=0][:12]; print('  top belt',[f'{NM[U[i]][1]}({NM[U[i]][0][:6]})' for i in hb])
