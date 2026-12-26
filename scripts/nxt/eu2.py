import sys; l=float(sys.argv[1])
src=open('eu.py').read().split("if __name__")[0].replace("('FRA','CZE','DEU','POL')","('FRA','CZE','DEU','POL','GUF','NCL')"); exec(src)
W='Paris;Val-de-Marne;Seine-Saint-Denis;Seine-et-Marne;Hauts-de-Seine;Essonne;Yvelines;Val-d\'Oise;Rhône;Bouches-du-Rhône;Haute-Garonne;Gironde;Hérault;Nord;Bas-Rhin;Alpes-Maritimes;Lot-et-Garonne;Praha12;Praha4;Praha11;Praha13;Cheb;KarlovyVary;Sokolov;Tachov;Domažlice;Teplice;ÚstínadLabem;Děčín;Chomutov;Most;Plzeň;Brno;Ostrava;Znojmo;Berlin;Leipzig(KreisfreieStadt);Dresden;Chemnitz;Hamburg;München(KreisfreieStadt);FrankfurtamMain;Stuttgart;Warszawa'.split(';')
D=defaultdict(float); us=['USA.5.30_1']
for a,b,u,f,s in csv.reader(open('s_VN.csv')):
    pass
m=run(l); R=m.R; ix=[[R.index('Mekong'),R.index('Saigon+SE')],[R.index('S-CentralCoast'),R.index('Highlands'),R.index('Hue-DaNang-QBinh')],[R.index('NorthCentral')],[R.index('North')]]
ks=[('avg',c) for c in('FR','CZ','DE')]+[k for k in S if k[0] in('FR','CZ','DE','PL') and (P.get(k[1],('',))[0] in W or k[1][:3] in('GUF','NCL') and np.mean(list(S[k].values()))>12)]
r={}
y0=lambda k:[S[k].get(o,0) for o in m.O]
for k in ks:
    g=np.random.default_rng(0); B=np.array([m.fit(y0(k),g) for _ in range(24)]); T=np.array([B[:,i].sum(1) for i in ix]).T; q=np.percentile(T,[10,90],axis=0)
    r['/'.join(P.get(k[1],k))]=[list(T.mean(0)),list((q[1]-q[0])/2),float(np.mean(y0(k))),[x for x,_ in sorted(S[k].items(),key=lambda t:-t[1])[:8]]]
json.dump(r,open(f'eu_{l}.json','w'))
