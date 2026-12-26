import json,csv,numpy as np
import fit as F, fit2 as G
from fit import D,IDb,gid
S=F.load('punjab_gb.csv',IDb); inv={}
for k,v in IDb.items(): inv.setdefault(v,k)
nm={x['properties']['shapeID']:x['properties']['shapeName'] for c in('GBR','NZL') for x in json.load(open(f'gb_{c}.json'))['features']}
G.K=np.array([[S[('IN',inv[d])].get(o,0) for o in D] for d in D])
col=lambda ks: np.mean([[S[('IN',k)].get(d,0) for d in D] for k in ks],0)
g={'har':['Ambala','Kurukshetra','Karnal','Kaithal','Panchkula','Sirsa','Fatehabad'],'ch':['Chandigarh'],'hp':['Una','Kangra','Hamirpur','Bilaspur','Solan','Mandi','Chamba'],'jk':['Kathua','Samba']}
ks=[[k for k,v in gid.items() if v[0] in n and ('IN',k) in S] for n in g.values()]; al={k for q in ks for k in q}|set(IDb)
G.NU=np.c_[tuple(col(k) for k in ks if k)+(col([k[1] for k in S if k[0]=='IN' and k[1] not in al]),)]; G.M=np.c_[G.K,G.NU]; G.S=S
sikh={}
for a,b,c in csv.reader(open('sikh_ew.csv')):
    if b=='Sikh': sikh[a]=int(c)
rows=sorted(((sikh.get(nm[k[1]],0) if k[0]=='GB' else np.mean(list(v.values()))),k) for k,v in S.items() if k[1] in nm)[::-1]
print('top Sikh LAs',sorted(sikh.items(),key=lambda x:-x[1])[:26]); print('missing names',[n for n,v in sorted(sikh.items(),key=lambda x:-x[1])[:26] if n not in nm.values()])
tot=[]
for c,n in(('GB',26),('NZ',12)):
    for m,k in [r for r in rows if r[1][0]==c][:n]:
        s,raw,dec,b,_=G.both(k,40); print(c,nm[k[1]],int(m),'raw',raw.round().astype(int),'untangled',dec.round().astype(int),'lo',b[0].round().astype(int),'hi',b[1].round().astype(int)); tot.append((m,dec)) if c=='GB' else 0
print('E&W weighted',np.average([t[1] for t in tot],axis=0,weights=[t[0] for t in tot]).round())
