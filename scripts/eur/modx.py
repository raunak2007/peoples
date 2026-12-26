import sys,os,json,csv,zipfile,unicodedata,numpy as np
from collections import defaultdict
own,l=sys.argv[1],float(sys.argv[2])
sys.path.insert(0,'../pb'); cw=os.getcwd(); os.chdir('../pb'); from reg import M; os.chdir(cw); M.lam=l
nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.replace('ı','i').replace('İ','I').replace('ø','o').replace('ß','ss')) if c.isalpha() and ord(c)<128).lower()
RG=dict(MA={'Rif (Nador/AlHoceima)':'Nador AlHoceima','Oujda+east':'BerkaneTaourirt OujdaAngad Jerada Figuig','Tangier/Tetouan':'Chefchaouen FahsAnjra Larache TangerAssilah Tetouan','Fes/Meknes/Taza':'Boulemane Fes Sefrou ZouaghaMoulayYacoub Taounate Taza ElHajeb Errachidia Ifrane Khenifra Meknes','Casa/Rabat coast':'Casablanca Mohammedia Rabat Sale SkhirateTemara Khemisset Kenitra SidiKacem BenSlimane ElJadida Safi','Khouribga/BeniMellal':'Khouribga Settat BeniMellal Azilal','Marrakech':'AlHaouz Chichaoua ElKelaadesSraghna Essaouira Marrakech','Souss+south':'AgadirIdaouTanane ChtoukaAitBaha InezganeAitMelloul Ouarzazate Taroudannt Tiznit Zagora AssaZag Guelmim TanTan Tata Laayoune'},
TR={'Istanbul/Marmara':'Istanbul Kocaeli Sakarya Bursa Yalova Tekirdag Edirne Kirklareli Balikesir Canakkale Bilecik Duzce Bolu','Aegean/Antalya':'Izmir Aydin Manisa Mugla Denizli Antalya Burdur Isparta Usak Kutahya','Afyon/Eskisehir':'Afyon Eskisehir','C Anatolia':'Konya Karaman Aksaray Nevsehir Nigde Kirsehir Kayseri Yozgat Ankara Kinkkale Cankiri Sivas','Black Sea':'Trabzon Rize Artvin Giresun Ordu Samsun Sinop Kastamonu Bartin Zinguldak Karabuk Amasya Tokat Corum Gumushane Bayburt','Cukurova/Maras/Antep':'Adana Mersin Hatay Osmaniye K.Maras Gaziantep Kilis','East mixed':'Erzurum Erzincan Kars Ardahan Elazig Malatya','Kurdish SE':'Diyarbakir Mardin Batman Siirt Sirnak Hakkari Van Mus Bitlis Agri Igdir Bingol Tunceli Sanliurfa Adiyaman'})[own]
def rd(c):
    z=zipfile.ZipFile(f'g_{c}.zip'); return [f['properties'] for f in json.loads(z.read(z.namelist()[0]))['features']]
L={nz(n):r for r,v in RG.items() for n in v.split()}; Q=rd({'MA':'MAR','TR':'TUR'}[own]); A1={f['GID_2']:f['NAME_1'] for f in Q}; A2={f['GID_2']:f['NAME_2'] for f in Q}
lev=(lambda u:A1[u]) if own=='TR' else (lambda u:u); mm={(A1 if own=='TR' else A2)[k] for k in A1}; bad={x for x in mm if nz(x) not in L}; assert not bad,bad
P={}
for c in 'NLD BEL FRA ESP ITA DEU AUT GBR DNK SWE CHE NOR'.split():
    for f in rd(c): P[f['GID_2']]=(f['NAME_2'],f['NAME_1'])
P.update({'GBR.1.36_1':('London','E'),'GBR.1.4_1':('Birmingham','E'),'GBR.1.54_1':('Manchester','E')}); V=defaultdict(list); W2=defaultdict(dict)
for a,b,u,f,s in csv.reader(open(f's_{own}.csv')):
    if u not in A1 or (b==own and f not in A1) or (b!=own and f not in P): continue
    V[(b,lev(f) if b==own else f,lev(u))].append(float(s))
    if b!=own: W2[(b,f)][u]=float(s)
S=defaultdict(dict)
for (b,f,u),v in V.items(): S[(b,f)][u]=np.mean(v)
org={k[1]:L[nz(k[1] if own=='TR' else A2[k[1]])] for k in S if k[0]==own}
CC=['NL','BE','FR','ES','IT','DE','AT','GB','DK','SE','CH','NO']
names=set(nz(x) for x in "Amsterdam;Rotterdam;'s-Gravenhage;DenHaag;Utrecht;Eindhoven;Tilburg;Gouda;Almere;Enschede;Deventer;Zaanstad;Arnhem;Bruxelles;Antwerpen;Limburg;Oost-Vlaanderen;Hainaut;Liège;VlaamsBrabant;Paris;Seine-Saint-Denis;Hauts-de-Seine;Yvelines;Val-d'Oise;Bouches-du-Rhône;Hérault;Nord;Rhône;Gironde;Bas-Rhin;Haut-Rhin;Gard;Haute-Garonne;Loiret;Ain;Corse-du-Sud;Doubs;Barcelona;Madrid;Murcia;Almería;Málaga;Girona;Tarragona;Valencia;Ceuta;Melilla;Illes Balears;Baleares;LasPalmas;Milano;Torino;Roma;Bologna;Verona;Modena;Bergamo;Brescia;ReggioNell'Emilia;Vicenza;Berlin;Hamburg;Köln;Duisburg;Düsseldorf;Dortmund;Frankfurt am Main;Stuttgart;München(KreisfreieStadt);Bremen;Mannheim;Gelsenkirchen;Hannover;Nürnberg;Augsburg(KreisfreieStadt);Wuppertal;Aachen;Offenbach am Main;Wien;Linz(Stadt);Bregenz;Innsbruck Stadt;Salzburg;WienerNeustadt(Stadt);GreaterLondon;London;Enfield;Hackney;Haringey;Birmingham;Manchester;Kensington and Chelsea;København;Høje-Taastrup;Ishøj;Århus;Aarhus;Odense;Stockholm;Göteborg;Malmö;Botkyrka;Södertälje;Zürich;Basel-Stadt;Genève;Oslo;Drammen".split(';'))
m=M(S,own,org,{}); R=m.R; o={'R':R,'rec':list(map(float,m.test(25))),'k':{}}
al=[k for k in S if k[0]!=own]; A=defaultdict(float)
wt={k:np.mean(list(S[k].values())) for k in al}
for c in CC:
    ks=[k for k in al if k[0]==c]
    for k in ks:
        for u,v in S[k].items(): S[('avg',c)][u]=S[('avg',c)].get(u,0)+v/len(ks)
U=[u for u in A1 if all(u in W2[k] for k in al)] ; X=np.log(np.array([[max(W2[k][u],.5) for u in U] for k in al])); X-=X.mean(1,keepdims=True)
cen=np.mean([X[[i for i,k in enumerate(al) if k[0]==c]].mean(0) for c in CC],0); ZI={k:X[i]-cen for i,k in enumerate(al)}
for c in CC: ZI[('avg',c)]=np.mean([ZI[k] for k in al if k[0]==c],0)
top=sorted(al,key=lambda k:-wt[k])[:12]
EX=json.load(open("ex.json")); sel=[k for k in al if k[1] in EX]
for k in sel:
    y=[S[k].get(x,0) for x in m.O]; g=np.random.default_rng(0); B=np.array([m.fit(y,g) for _ in range(16)]); q=np.percentile(B,[10,90],axis=0)
    raw=sorted(W2[k].items() if k[0]!='avg' else S[k].items(),key=lambda t:-t[1])[:6]; t=np.argsort(-ZI[k])[:5]
    o['k'][(k[0]+' '+('AVG' if k[0]=='avg' else '/'.join(P[k[1]]))) if k[0]!='avg' else k[1]+' AVERAGE']=[list(B.mean(0)),list((q[1]-q[0])/2),float(np.mean(y)),[(A2[x]+'/'+A1[x][:7]) if x in A2 else x for x,_ in raw],[f'{A2[U[i]]}/{A1[U[i]][:6]} {np.exp(ZI[k][i]):.0f}' for i in t],k[1]]
json.dump(o,open(f'x_{own}_{l}.json','w'))
