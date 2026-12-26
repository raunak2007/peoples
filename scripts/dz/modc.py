import sys,os,json,csv,zipfile,unicodedata,numpy as np
from collections import defaultdict
own,l=sys.argv[1],float(sys.argv[2])
sys.path.insert(0,'../pb'); cw=os.getcwd(); os.chdir('../pb'); from reg import M; os.chdir(cw); M.lam=l
nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.replace('ı','i').replace('İ','I').replace('ø','o').replace('ß','ss')) if c.isalpha() and ord(c)<128).lower()
RG={'Kabylie':'TiziOuzou Bejaia Bouira','Algiers area':'Alger Blida Boumerdes Tipaza','Inner centre':'Medea AinDefla Chlef Djelfa Tissemsilt Laghouat','Oran+west':'Oran Mostaganem AinTemouchent SidiBelAbbes Mascara Relizane Saida Tiaret','Tlemcen':'Tlemcen Naama','Setif/BBA/MSila':'Setif BordjBouArreridj MSila','Constantine/NE':'Constantine Mila Jijel Skikda Annaba Guelma ElTarf SoukAhras','Aures/SE':'Batna Khenchela OumelBouaghi Tebessa Biskra','Sahara':'Adrar Bechar ElBayadh ElOued Ghardaia Illizi Ouargla Tamanghasset Tindouf'}
def rd(c):
    z=zipfile.ZipFile(f'g_{c}.zip'); return [f['properties'] for f in json.loads(z.read(z.namelist()[0]))['features']]
L={nz(n):r for r,v in RG.items() for n in v.split()}
N1={f['properties']['GID_1']:f['properties']['NAME_1'] for f in json.load(open('n/dza1.json'))['features']}
import re
def ym(f): return dict(re.findall(r'GID: (\S+)\n\s+admin_name: (.+)',open(f,encoding='utf8').read()))
Y={k:v.strip("'\"") for k,v in ym('n/dza2.yaml').items() if k.count('.')==2}
A2=Y; A1={k:N1['.'.join(k.split('.')[:2])+'_1'] for k in Y}
bad={x for x in A1.values() if nz(x) not in L}; assert not bad,bad
lev=lambda u:A1[u]
P={k:(v,'CA'+k.split('.')[1]) for k,v in ym('n/can2.yaml').items() if k.count('.')==2}
for c in 'FRA BEL ESP DEU GBR CHE ITA'.split():
    for f in rd(c): P[f['GID_2']]=(f['NAME_2'],f['NAME_1'])
P.update({'GBR.1.36_1':('London','E'),'GBR.1.4_1':('Birmingham','E'),'GBR.1.54_1':('Manchester','E')})
V=defaultdict(list); W2=defaultdict(dict)
for a,b,u,f,s in csv.reader(open(f's_{own}.csv')):
    if u not in A1 or (b==own and f not in A1) or (b!=own and f not in P): continue
    V[(b,lev(f) if b==own else f,lev(u))].append(float(s))
    if b!=own: W2[(b,f)][u]=float(s)
S=defaultdict(dict)
for (b,f,u),v in V.items(): S[(b,f)][u]=np.mean(v)
org={k[1]:L[nz(k[1] if True else A2[k[1]])] for k in S if k[0]==own}
CC=['FR','CA','BE','ES','GB','DE','CH','IT']
names=set(nz(x) for x in "Amsterdam;Rotterdam;'s-Gravenhage;DenHaag;Utrecht;Eindhoven;Tilburg;Gouda;Almere;Enschede;Deventer;Zaanstad;Arnhem;Bruxelles;Antwerpen;Limburg;Oost-Vlaanderen;Hainaut;Liège;VlaamsBrabant;Paris;Seine-Saint-Denis;Hauts-de-Seine;Yvelines;Val-d'Oise;Bouches-du-Rhône;Hérault;Nord;Rhône;Gironde;Bas-Rhin;Haut-Rhin;Gard;Haute-Garonne;Loiret;Ain;Corse-du-Sud;Doubs;Barcelona;Madrid;Murcia;Almería;Málaga;Girona;Tarragona;Valencia;Ceuta;Melilla;Illes Balears;Baleares;LasPalmas;Milano;Torino;Roma;Bologna;Verona;Modena;Bergamo;Brescia;ReggioNell'Emilia;Vicenza;Berlin;Hamburg;Köln;Duisburg;Düsseldorf;Dortmund;Frankfurt am Main;Stuttgart;München(KreisfreieStadt);Bremen;Mannheim;Gelsenkirchen;Hannover;Nürnberg;Augsburg(KreisfreieStadt);Wuppertal;Aachen;Offenbach am Main;Wien;Linz(Stadt);Bregenz;Innsbruck Stadt;Salzburg;WienerNeustadt(Stadt);Montréal;Laval;Longueuil;Champlain;Québec;Ottawa;Gatineau;Toronto;Essonne;Seine-et-Marne;Val-de-Marne;Loire;Isère;Moselle;Meurthe-et-Moselle;Pas-de-Calais;Var;Alpes-Maritimes;Vaucluse;Haute-Savoie;Puy-de-Dôme;Seine-Maritime;Alicante;GreaterLondon;London;Enfield;Hackney;Haringey;Birmingham;Manchester;Kensington and Chelsea;København;Høje-Taastrup;Ishøj;Århus;Aarhus;Odense;Stockholm;Göteborg;Malmö;Botkyrka;Södertälje;Zürich;Basel-Stadt;Genève;Oslo;Drammen".split(';'))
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
top=sorted(al,key=lambda k:-wt[k])[:12]+sorted([k for k in al if k[0]=='CA'],key=lambda k:-wt[k])[:12]; json.dump({'|'.join(k):[P[k[1]],{A1[u]:0 for u in []},wt[k],{r:float(np.mean([ZI[k][i] for i,u in enumerate(U) if L[nz(A1[u])]==r])) for r in RG}] for k in al},open(f'zc_{own}_{l}.json','w'))
C=json.load(open('cc.json')); sel=[k for k in al if k[0]=='CA' and any(P[k[1]][0]==n and P[k[1]][1] in p for n,p in C)]
for k in sel:
    y=[S[k].get(x,0) for x in m.O]; g=np.random.default_rng(0); B=np.array([m.fit(y,g) for _ in range(16)]); q=np.percentile(B,[10,90],axis=0)
    raw=sorted(W2[k].items() if k[0]!='avg' else S[k].items(),key=lambda t:-t[1])[:6]; t=np.argsort(-ZI[k])[:5]
    o['k'][(k[0]+' '+('AVG' if k[0]=='avg' else '/'.join(P[k[1]]))) if k[0]!='avg' else k[1]+' AVERAGE']=[list(B.mean(0)),list((q[1]-q[0])/2),float(np.mean(y)),[(A2[x]+'/'+A1[x][:7]) if x in A2 else x for x,_ in raw],[f'{A2[U[i]]}/{A1[U[i]][:6]} {np.exp(ZI[k][i]):.0f}' for i in t],k[1]]
json.dump(o,open(f'c_{own}_{l}.json','w'))
