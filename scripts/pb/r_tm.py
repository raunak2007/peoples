import sys; from reg import *; M.lam=float(sys.argv[2]) if len(sys.argv)>2 else .1
uk=sys.argv[1]=='uk'
R={'Chennai':'Chennai Kancheepuram Kanchipuram Thiruvallur Tiruvallur Chengalpattu Chengalpattu','North TN':'Vellore Tiruvannamalai Viluppuram Villupuram Cuddalore Puducherry Ranipet Tirupathur Tirupattur Kallakurichi','West TN':'Coimbatore Tiruppur Erode Salem Namakkal TheNilgiris Nilgiris Karur Dharmapuri Krishnagiri','South TN':'Madurai Dindigul Theni Virudunagar Sivaganga Sivagangai Ramanathapuram Thoothukkudi Thoothukudi Tuticorin Tirunelveli Tenkasi Kanniyakumari Kanyakumari'}
LR={'SL North':'Jaffna Kilinochchi Mullaitivu Mannar Vavuniya','SL East':'Trincomalee Batticaloa'}
nd=lambda s:s.replace(' District','').replace(' ','')
if uk:
    g={x['properties']['shapeID']:nd(x['properties']['shapeName']) for x in json.load(open('gb_LKA.json'))['features']}; I=GST; tn={k:v[0].replace(' ','') for k,v in I.items() if v[1] in('Tamil Nadu','Puducherry') and nz(v[0]) not in('mahe','yanam')}
    A,B=load('lk_gb.csv'),load('tn_gb.csv'); D={k:v for k,v in g.items()}; du=lambda u:u
else:
    L=gz('LKA2.zip'); g={}; 
    for a,b,c,_ in L: g['.'.join(a.split('.')[:2])]=c
    I=IN; tn={k:v[0] for k,v in I.items() if v[1] in('TamilNadu','Puducherry') and nz(v[0]) not in('mahe','yanam')}
    A,B=load('lk_gadm.csv'),load('tn_gadm.csv'); du=lambda u:'.'.join(u.split('.')[:2])
S=defaultdict(dict); T=defaultdict(lambda:defaultdict(list))
for k,v in A.items():
    k2=('X',du(k[1])) if k[0]=='LK' else (('X',k[1]) if k[1] in tn else k)
    for u,s in v.items():
        if du(u) in g: T[k2][du(u)].append(s)
for k,v in B.items():
    k2=('X',du(k[1])) if k[0]=='LK' else (('X',k[1]) if k[1] in tn else k)
    for u,s in v.items():
        if u in tn: T[k2][u].append(s)
for k,v in T.items(): S[k]={u:np.mean(s) for u,s in v.items()}
org={k:lab(n,R,'Central TN') for k,n in tn.items()}; org.update({k:lab(n,LR,'Other SL') for k,n in g.items()})
m=M(S,'X',org,{}); N=defaultdict(list)
for k,v in I.items():
    if k not in tn and ('IN',k) in S: N[v[1]].append([S[('IN',k)].get(d,0) for d in m.O])
m.A=np.c_[(m.K,)+tuple(np.mean(v,0) for v in N.values())]
print(len(m.O),'orig',len(N),'nuis',{r:sum(1 for o in org.values() if o==r) for r in m.R}, 'central:',[tn[k] for k in tn if org[k]=='Central TN'])
def avg(cs):
    o=[]
    for c in cs:
        ks=[k for k in S if k[0]==c]; DD=defaultdict(float)
        for k in ks:
            for d,v in S[k].items(): DD[d]+=v/len(ks)
        if ks: S[('avg',c)]=DD; o.append((c+' avg',('avg',c)))
    return o
if uk: G=gbn('GBR'); pl=[(n,('GB',G.get(n))) for n in 'Harrow;Brent;Ealing;Redbridge;Newham;Croydon;Merton;Sutton;Kingston upon Thames;Lewisham;Greenwich;Barnet;Hounslow;Hillingdon;Waltham Forest;Milton Keynes;Leicester;Coventry;Birmingham;Reading;Slough'.split(';')]
else: pl=cty('USA','SanDiego/California;SantaClara/California;Alameda/California;LosAngeles/California;Orange/California;King/Washington;Dallas/Texas;Collin/Texas;Harris/Texas;Travis/Texas;Middlesex/NewJersey;Hudson/NewJersey;Queens/NewYork;Richmond/NewYork;Middlesex/Massachusetts;Cook/Illinois;Fulton/Georgia;Forsyth/Georgia;Wake/NorthCarolina;Loudoun/Virginia;Fairfax/Virginia;Allegheny/Pennsylvania;Oakland/Michigan'.split(';'))+cty('CAN','Toronto;Peel;York/Ontario;Durham;Waterloo;Ottawa/Ontario;GreaterVancouver'.split(';'))+cty('AUS',['Cumberland','Parramatta','Blacktown','Casey','Monash','GreaterDandenong'])+avg('MY SG DE CH FR NO DK NL AE'.split())
print(m.R,'err',m.test(60)); ix=m.R.index; TA=[ix(r) for r in m.R if 'TN' in r or r=='Chennai']; SL=[ix('SL North'),ix('SL East')]; OS=ix('Other SL')
for n,k in pl:
    if k not in S: print(n,'-'); continue
    y=[S[k].get(o,0) for o in m.O]; r=np.random.default_rng(0); B_=np.array([m.fit(y,r) for _ in range(30)]); b=B_.mean(0)
    f=B_[:,SL].sum(1)/np.maximum(B_[:,SL].sum(1)+B_[:,TA].sum(1),1e-9)*100; f2=(B_[:,SL].sum(1)+B_[:,OS])
    q=np.percentile(f,[10,90]); t=b[TA]/b[TA].sum()*100
    print(f"{n[:24]:<25}{np.mean(y):>6.0f} SLN {b[SL[0]]:.0f} SLE {b[SL[1]]:.0f} otherSL {b[OS]:.0f} | SLTamil/(SLT+IndT) {f.mean():.0f} ±{(q[1]-q[0])/2:.0f} upper(all SL) {f2.mean():.0f} | Indian split",{m.R[i]:int(round(x)) for i,x in zip(TA,t)})
