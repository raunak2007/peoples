import csv,zipfile,numpy as np,em
from collections import Counter
pn={l.split('\t')[1]:l.split('\t')[2] for l in zipfile.ZipFile('../ca/geoCA.zip').read('CA.txt').decode().splitlines()}
pa={r['GEO_DESC'][-3:]:float(r['OBS_VALUE'] or 0) for r in csv.DictReader(open('pa_FSA.csv')) if r['CHARACTERISTIC']=='607'}
H={'mal':'BRAR SIDHU DHALIWAL SEKHON SRAN DEOL GREWAL DHINDSA BOPARAI TOOR'.split(),'doa':'JOHAL PUREWAL SAHOTA SANGHA SANGHERA BAINS HEER DOSANJH ATWAL THANDI SAMRA HOTHI HAYER KOONER DHESI'.split(),'maj':'RANDHAWA BAJWA KAHLON PANNU SOHAL AUJLA CHHINA'.split()}
G='L6P;L6R;L6S L6T;L6Y;L6X L7A;L6V L6W L6Z;L7C;L4T;L5M L5N L5V L5W L5R;M9V M9W;V3W;V3X;V3S;V3V V3T V3R;V4N;V4C;V5X V5P V5W V5R;V6V V6X V6Y V7A V7C V7E;V2T;V2S V4X V2R V3G;T3J;T1Y T3N T1X T1Z T3K;T6L T6K;T6T;T6X T6W;R2P;R2R R2V R3X'.split(';')
r=np.random.default_rng(0)
# 40 refits of the surname table, resampling training divisions
TT=[]
for _ in range(25):
    i=r.choice(len(em.W),len(em.W)); TT.append(em.theta(em.W[i],em.X[i],120))
for g in G:
    z=g.split(); c=Counter()
    for q in z: c.update(em.F[q])
    x=np.array([c[s] for s in em.SN],float); n=int(x.sum()); m=em.mix(x,em.T)
    B=np.array([em.mix(r.multinomial(n,x/n),t) for t in TT for _ in range(4)]); lo,hi=np.percentile(B,[10,90],axis=0)
    h=np.array([sum(c[s] for s in H[k]) for k in('mal','doa','maj')]); hh=(100*h/h.sum()).round().astype(int)
    f=lambda v:(100*v).round().astype(int)[[1,2,0]]
    print(g,'|',[pn.get(q) for q in z][:3],'| Punjabi',int(sum(pa.get(q,0) for q in z)),'names',n,'ML/DO/MA',f(m),'lo',f(lo),'hi',f(hi),'hand',hh,h.sum())
