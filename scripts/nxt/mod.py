import sys,os,json,csv,zipfile,unicodedata,numpy as np
from collections import defaultdict
C,lams=sys.argv[1],[.1,.03,.3]
sys.path.insert(0,'../pb'); cw=os.getcwd(); os.chdir('../pb'); av=sys.argv; from reg import M; os.chdir(cw)
I=dict(VN='VNM',NG='NGA',ET='ETH',GH='GHA',GT='GTM',SV='SLV',HT='HTI')[C]; FBN=dict(VN='Vietnam',NG='Nigeria',ET='Ethiopia',GH='Ghana',GT='Guatemala',SV='El Salvador',HT='Haiti')[C]
nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.replace('đ','d').replace('Đ','D')) if c.isalpha() and ord(c)<128).lower()
RG=dict(
VN={'North':'HaNoi HaiPhong HaiDuong HungYen ThaiBinh NamDinh NinhBinh HaNam VinhPhuc BacNinh BacGiang QuangNinh ThaiNguyen PhuTho HoaBinh SonLa LaiChau DienBien LaoCai YenBai HaGiang CaoBang BacKan LangSon TuyenQuang','NorthCentral':'ThanhHoa NgheAn HaTinh','Hue-DaNang-QBinh':'QuangBinh QuangTri ThuaThienHue DaNang QuangNam','S-CentralCoast':'QuangNgai BinhDinh PhuYen KhanhHoa NinhThuan BinhThuan','Highlands':'KonTum GiaLai DakLak DakNong LamDong','Saigon+SE':'HoChiMinh DongNai BinhDuong BaRiaVungTau TayNinh BinhPhuoc','Mekong':'LongAn TienGiang BenTre TraVinh VinhLong DongThap AnGiang KienGiang CanTho HauGiang SocTrang BacLieu CaMau'},
NG={'Yoruba SW':'Ogun Oyo Osun Ondo Ekiti Kwara','Lagos':'Lagos','Igbo SE':'Abia Anambra Ebonyi Enugu Imo','Edo-Delta':'Edo Delta','NigerDelta E':'Rivers Bayelsa AkwaIbom CrossRiver','Abuja+Middle':'FederalCapitalTerritory Benue Plateau Kogi Nasarawa Niger','Far North':'Adamawa Bauchi Borno Gombe Jigawa Kaduna Kano Katsina Kebbi Sokoto Taraba Yobe Zamfara'},
ET={'Addis':'AddisAbeba','Amhara':'Amhara','Oromia':'Oromia','Tigray':'Tigray','South':'SouthernNationsNationalities GambelaPeoples','East(Somali/Harar/DD/Afar)':'Somali HarariPeople DireDawa Afar','Benishangul':'BenshangulGumaz'},
GH={'Ashanti+Bono':'Ashanti Bono BonoEast Ahafo','Accra':'GreaterAccra','Eastern':'Eastern','Central+Western':'Central Western WesternNorth','Volta':'Volta Oti','North':'NorthEast Northern Savannah UpperEast UpperWest'},
GT={'W Highlands':'Huehuetenango SanMarcos Quezaltenango Totonicapan Solola Quiche','Verapaz+Peten':'AltaVerapaz BajaVerapaz Peten','Capital+Chimalt':'Guatemala Sacatepequez Chimaltenango','S Coast':'Escuintla Suchitepequez Retalhuleu','East':'Chiquimula Zacapa Izabal ElProgreso Jalapa Jutiapa SantaRosa'},
SV={'West':'Ahuachapan SantaAna Sonsonate','SanSalv+LaLib':'SanSalvador LaLibertad','Chalatenango':'Chalatenango','Center E':'Cuscatlan LaPaz SanVicente Cabanas','East':'Usulutan SanMiguel Morazan LaUnion'},
HT={'Port-au-Prince/Ouest':'Ouest','North':'Nord NordEst NordOuest','Artibonite+Centre':'LArtibonite Centre','South':'Sud SudEst GrandAnse Nippes'})[C]
z=zipfile.ZipFile(f'g_{I}.zip'); F=[f['properties'] for f in json.loads(z.read(z.namelist()[0]))['features']]
L={nz(n):r for r,v in RG.items() for n in v.split()}; miss={f['NAME_1'] for f in F if nz(f['NAME_1']) not in L}; assert not miss,miss
A1={f['GID_2']:f['NAME_1'] for f in F}; A2={f['GID_2']:f['NAME_2'] for f in F}
lev=(lambda u:A1[u]) if C in('VN','NG','SV','GT') else (lambda u:u)
V=defaultdict(list); um=set()
for a,b,u,f,s in csv.reader(open(f's_{C}.csv')):
    if u not in A1 or (b==C and f not in A1): um.add(u if u not in A1 else f); continue
    V[(b,lev(f) if b==C else f,lev(u))].append(float(s))
S=defaultdict(dict)
for (b,f,u),v in V.items(): S[(b,f)][u]=np.mean(v)
units=[k[1] for k in S if k[0]==C]; org={u:L[nz(u if u in set(A1.values()) else A1[u])] for u in units}; nmu=lambda u:u if u in A1.values() else A2[u]+'/'+A1[u][:6]
fb=json.load(open('fb.json')); mp=json.load(open('../us3/map.json')); G={}
for v in mp.values(): G.setdefault(v[0],v)
AA={'09110':'09003','09120':'09001','09170':'09009','09140':'09009','09190':'09001','09180':'09011','09130':'09007'}
ks=[k[3:] for k in sorted((k for k in fb if k[:3]=='050'),key=lambda k:-fb[k][FBN][0])]
seen=set(); K=[]
for k in ks:
    kk=AA.get(k,k)
    if kk in G and kk not in seen and ('US',G[kk][1]) in S: seen.add(kk); K.append((kk,fb['050'+k][FBN]))
nT=int(sys.argv[2]) if len(sys.argv)>2 else 45
K=K[:nT]; out={}
print('\n###',C,'units',len(units),'unmatched',len(um))
for l in lams:
    M.lam=l; m=M(S,C,org,{}); 
    if l==.1: print(m.R,'recovery',m.test(25))
    for k,p in K: a,b,q=m.est(('US',G[k][1]),14 if l==.1 else 6); out.setdefault(k,[G[k][2]+'/'+G[k][3],p,a]).append((b,(q[1]-q[0])/2))
O=[u for u in m.O if all(S[('US',G[k][1])].get(u,0)>0 for k,_ in K)]
Y=np.log(np.array([[S[('US',G[k][1])][u] for u in O] for k,_ in K])); W=np.array([p[0] for _,p in K])**.5; W/=W.sum(); Z=Y-Y.mean(1,keepdims=True); Z-=(W[:,None]*Z).sum(0)
for j,(k,_) in enumerate(K):
    n,p,a,x,y,w=out[k]; t=np.argsort(-Z[j])[:5]
    print(f'{n.replace(" County","")[:27]:<27}{p[0]:>7.0f}{a:>6.0f} ',' '.join(f'{v:>3.0f}' for v in x[0]),'±',' '.join(f'{v:>2.0f}' for v in x[1]),'| lo',' '.join(f'{v:.0f}' for v in y[0]),'| hi',' '.join(f'{v:.0f}' for v in w[0]),'|',', '.join(f'{nmu(O[i])} {np.exp(Z[j,i]):.1f}' for i in t))
X=np.array([v[3][0] for v in out.values()]); P=np.array([v[1][0] for v in out.values()]); print('mean',((X*P[:,None]).sum(0)/P.sum()).round())
lean=[[float(np.exp(Z[j][[i for i,u in enumerate(O) if org[u]==r]].mean())) if any(org[u]==r for u in O) else None for r in m.R] for j in range(len(K))]
json.dump(dict(R=m.R,k={k:[v[0],v[1][0],list(v[3][0]),lean[j]] for j,(k,v) in enumerate(out.items())}),open(f'o_{C}.json','w'))
