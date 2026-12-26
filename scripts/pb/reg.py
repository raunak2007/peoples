import csv,json,sys,zipfile,re,numpy as np
from collections import defaultdict
from scipy.optimize import nnls
from shapely.geometry import shape
from shapely.strtree import STRtree
def gz(fn,geo=False):
    z=zipfile.ZipFile(fn); return [(f['properties']['GID_2'],f['properties']['NAME_2'],f['properties']['NAME_1'],shape(f['geometry']) if geo else 0) for f in json.loads(z.read(z.namelist()[0]))['features']]
IN={a:(b,c) for a,b,c,_ in gz('ind2.zip')}; GST=json.load(open('gbst.json'))
nz=lambda s:re.sub('[^a-z]','',s.lower())
GJ={'Charotar/Central':'Anand Kheda Vadodara PanchMahals Mahisagar Dahod Dohad ChhotaUdaipur','Ahmedabad':'Ahmadabad','North':'Mahesana Patan BanasKantha SabarKantha Aravalli Aravali Gandhinagar','Saurashtra':'Amreli Bhavnagar Botad Batod DevbhumiDwarka GirSomnath Jamnagar Junagadh Morbi Porbandar Rajkot Surendranagar','Kutch':'Kachchh','South':'Surat Navsari Bharuch Valsad Tapi Narmada TheDangs'}
TL={'Hyderabad':'Hyderabad Hydrabad RangaReddy Rangareddy Medchal','Rest of Telangana':None,'Krishna-Guntur-Nellore':'Guntur Krishna Prakasam Nellore SriPottiSriramuluNellore','Godavari/North coast':'EastGodavari WestGodavari Srikakulam Vizianagaram Visakhapatnam Yanam','Rayalaseema':'Anantapur Chittoor Kurnool Y.S.R. Kadapa(YSR)'}
PKR={'AJK':'AzadKashmir','Potohar':'Rawalpindi IslamabadCapitalTerritory Islamabad Jhelum Chakwal Attock','Gujrat-Sialkot-Gujranwala':'Gujrat MandiBahauddin Gujranwala Sialkot Narowal Hafizabad','Lahore':'Lahore Sheikhpura Kasur Okara','Faisalabad-Sargodha':'Faisalabad TobaTekSingh Jhang Sargodha Khushab Bhakkar Mianwali','South Punjab':'Multan Sahiwal Khanewal Vihari Lodhran Pakpattan Bahawalpur Bahawalnagar RahimYarKhan DeraGhaziKhan Layyah Muzaffargarh Rajanpur','Karachi/Sindh':'Karachi Hyderabad Sukkur Larkana Khairpur Badin Dadu Ghotki Jacobabad Jamshoro Kashmore Matiari Mirpurkhas MirpurKhas NausheroFeroze Nawabshah QambarShahdadkot Sanghar Shikarpur TandoAllahyar TandoMuhammadKhan Tharparkar Thatta Umerkot'}
def lab(name,R,default=None):
    for r,v in R.items():
        if v and nz(name) in {nz(x) for x in v.split()}: return r
    return default
def load(fn):
    S=defaultdict(dict)
    for a,b,u,f,s in csv.reader(open(fn)): S[(b,f)][u]=float(s)
    return S
class M:
    lam=.3
    def __init__(s,S,own,org,groups):
        # org: {id:region}; own country code; groups {friend id: nuisance name}
        s.S,s.O=S,[o for o in org if (own,o) in S]; s.org=org; s.R=list(dict.fromkeys(org.values()))
        K=np.array([[S[(own,d)].get(o,0) for o in s.O] for d in s.O]); N=defaultdict(list)
        for i,n in groups.items():
            if (own,i) in S and i not in org: N[n].append([S[(own,i)].get(d,0) for d in s.O])
        s.A=np.c_[(K,)+tuple(np.mean(v,0) for v in N.values())]; s.K=K; s.reg=np.array([s.R.index(org[o]) for o in s.O])
    def fit(s,y,r=None):
        y=np.array(y,float); n=len(y)
        if r is not None: y=y*np.exp(r.normal(0,.08,n))
        w=1/np.maximum(y,y.max()*.03); ix=r.choice(n,n) if r is not None else np.arange(n); sc=s.A.max(0); P=np.zeros((n,s.A.shape[1])); P[:,:n]=np.eye(n)-(s.reg[:,None]==s.reg)/np.bincount(s.reg)[s.reg][:,None]
        u=1/np.array([s.K[i,i] for i in range(n)]); med=np.median(s.A[:,:n].sum(0)); P=P*s.lam*med/y.mean()
        x,_=nnls(np.r_[(s.A/1.0*w[:,None])[ix],P],np.r_[(y*w)[ix],np.zeros(n)]); x=x[:n]
        g=np.bincount(s.reg,weights=x,minlength=len(s.R)); return 100*g/max(g.sum(),1e-9)
    def est(s,key,n=30):
        y=[s.S[key].get(o,0) for o in s.O]; r=np.random.default_rng(0); B=np.array([s.fit(y,r) for _ in range(n)]); return np.mean(y),B.mean(0),np.percentile(B,[10,90],axis=0)
    def test(s,n=100):
        r=np.random.default_rng(1); E=[]
        for _ in range(n):
            a=r.dirichlet([1]*len(s.R)); m=np.zeros(len(s.O))
            for j in range(len(s.R)): i=np.flatnonzero(s.reg==j); m[i]=a[j]*r.dirichlet([2]*len(i))
            E.append(abs(s.fit(s.K@m*np.exp(r.normal(0,.08,len(s.O))))-100*a))
        return np.mean(E,0).round(1)
def show(m,title,places,n=30):
    print('\n##',title,m.R,'| recovery err',m.test())
    for name,key in places:
        if key not in m.S: print(name,'-'); continue
        v,b,q=m.est(key,n); print(f'{name:<26}{v:>7.0f}',b.round().astype(int),'±',((q[1]-q[0])/2).round().astype(int))
def cty(c,want):
    d=[(a,b,s) for a,b,s,_ in gz(f'g41_{c}.zip')]; out=[]
    for w in want:
        n,_,st=w.partition('/'); h=[a for a,b,s in d if nz(b)==nz(n) and (not st or nz(s)==nz(st))]; out.append((w,({'USA':'US','CAN':'CA','AUS':'AU','NZL':'NZ'}[c],h[0] if h else None)))
    return out
gbn=lambda c:{x['properties']['shapeName']:x['properties']['shapeID'] for x in json.load(open(f'gb_{c}.json'))['features']}
US='Middlesex/NewJersey;Hudson/NewJersey;Bergen/NewJersey;Queens/NewYork;Nassau/NewYork;Philadelphia/Pennsylvania;Bucks/Pennsylvania;Cook/Illinois;DuPage/Illinois;Lake/Illinois;Gwinnett/Georgia;Forsyth/Georgia;Fulton/Georgia;Harris/Texas;FortBend/Texas;Dallas/Texas;Collin/Texas;Denton/Texas;Travis/Texas;LosAngeles/California;Orange/California;SantaClara/California;Alameda/California;King/Washington;Loudoun/Virginia;Fairfax/Virginia;Wake/NorthCarolina;Mecklenburg/NorthCarolina;Oakland/Michigan'.split(';')
