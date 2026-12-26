import sys,os,json,csv,zipfile,unicodedata,numpy as np
from collections import defaultdict
sys.path.insert(0,'../pb'); cw=os.getcwd(); os.chdir('../pb'); from reg import M; os.chdir(cw)
src=open('mod.py').read(); nz=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.replace('đ','d').replace('Đ','D')) if c.isalpha() and ord(c)<128).lower()
i=src.index("VN={'North'")+3; RG=eval(src[i:src.index("},\nNG=")+1])
def rd(c):
    z=zipfile.ZipFile(f'g_{c}.zip'); return [f['properties'] for f in json.loads(z.read(z.namelist()[0]))['features']]
A1={f['GID_2']:f['NAME_1'] for f in rd('VNM')}; L={nz(n):r for r,v in RG.items() for n in v.split()}
P={}
for c in('FRA','CZE','DEU','POL'):
    for f in rd(c): P[f['GID_2']]=(f['NAME_2'],f['NAME_1'])
V=defaultdict(list); un=defaultdict(set)
for fn in('s_VN.csv','eu_VN.csv'):
    for a,b,u,f,s in csv.reader(open(fn)):
        if b=='US' or u not in A1: continue
        if b!='VN' and f not in P: un[b].add(f)
        V[(b,A1[f] if b=='VN' else f,A1[u])].append(float(s))
print({k:(len(v),sorted(v)[:8]) for k,v in un.items()}); print([k for k in P if k[:3]=='FRA'][:4],len([k for k in P if k[:3]=='FRA']))
S=defaultdict(dict)
for (b,f,u),v in V.items(): S[(b,f)][u]=np.mean(v)
org={k[1]:L[nz(k[1])] for k in S if k[0]=='VN'}
for c in('FR','CZ','DE','PL'):
    ks=[k for k in S if k[0]==c]; D=defaultdict(float)
    for k in ks:
        for u,v in S[k].items(): D[u]+=v/len(ks)
    S[('avg',c)]=D
def run(l): M.lam=l; return M(S,'VN',org,{})
if __name__=='__main__':
    G=lambda v:(v[R.index('Mekong')]+v[R.index('Saigon+SE')], sum(v[R.index(r)] for r in('S-CentralCoast','Highlands','Hue-DaNang-QBinh')),v[R.index('NorthCentral')],v[R.index('North')])
    ms={l:run(l) for l in(.1,.03,.3)}; R=ms[.1].R; o={}
    for c,n in(('FR',20),('CZ',26),('DE',26),('PL',6)):
        ks=sorted([k for k in S if k[0]==c],key=lambda k:-np.mean(list(S[k].values())))[:n]
        if c=='FR': ks+=[k for k in S if k[0]=='FR' and P.get(k[1],('',))[0] in('Paris','Seine-Saint-Denis','Val-de-Marne','Hauts-de-Seine','Seine-et-Marne','Essonne','Yvelines',"Vald'Oise","Val-d'Oise",'Rhône','Bouches-du-Rhône','Haute-Garonne','Hérault','Nord','Lot-et-Garonne','Allier','Gironde','Isère','Alpes-Maritimes') and k not in ks]
        if c=='CZ': ks+=[k for k in S if k[0]=='CZ' and any(x in P[k[1]][0] for x in('Praha','Brno','Cheb','Ostrava','Plze','Sokolov','Karlov')) and k not in ks]
        if c=='DE': ks+=[k for k in S if k[0]=='DE' and P[k[1]][0] in('Berlin','Leipzig','Dresden','Chemnitz','Rostock','Magdeburg','München','Hamburg','Stuttgart','Köln','FrankfurtamMain','Hannover','Nürnberg','Erfurt','MünchenLandkreis') and k not in ks]
        for k in [('avg',c)]+ks:
            a,b,q=ms[.1].est(k,16); r=[G(ms[l].est(k,5)[1]) for l in(.03,.3)]; h=(q[1]-q[0])/2
            nm=c+' AVERAGE' if k[0]=='avg' else '/'.join(P.get(k[1],(k[1],'?')))
            print(f'{nm[:40]:<40}{a:>5.0f} S/C/NC/N',' '.join(f'{x:.0f}' for x in G(b)),'± N',f'{h[R.index("North")]:.0f}','NC',f'{h[R.index("NorthCentral")]:.0f}','| .03',' '.join(f'{x:.0f}' for x in r[0]),'| .3',' '.join(f'{x:.0f}' for x in r[1]),'| top',', '.join(f'{x}' for x,_ in sorted(S[k].items(),key=lambda t:-t[1])[:6]))
