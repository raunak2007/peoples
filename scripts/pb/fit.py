import csv,json,re,zipfile,numpy as np
from collections import defaultdict
from scipy.optimize import nnls
R={'Majha':['Amritsar','Gurdaspur','Pathankot','Tarn Taran'],'Doaba':['Jalandhar','Hoshiarpur','Kapurthala','Shahid Bhagat Singh Nagar'],'Puadh':['Rupnagar','Sahibzada Ajit Singh Nagar','Fatehgarh Sahib'],'Malwa':['Barnala','Bathinda','Faridkot','Fazilka','Firozpur','Ludhiana','Mansa','Moga','Muktsar','Patiala','Sangrur']}
D=[d for v in R.values() for d in v]; reg={d:r for r,v in R.items() for d in v}
pop=dict(zip(D,[2490656,1615626,682707,1119627,2193590,1586625,815168,612310,684627,994628,600163,595527,1388525,617508,1180483,848745,3498739,769751,995746,901896,1895686,1655169]))
gid=json.load(open('gbids.json')); 
def gadm(c):
    z=zipfile.ZipFile(f'g41_{c}.zip' if c!='IND' else 'ind2.zip'); return {f['properties']['GID_2']:(f['properties']['NAME_2'],f['properties']['NAME_1']) for f in json.loads(z.read(z.namelist()[0]))['features']}
sq=lambda s:s.replace(' ','').replace('Muktsar','Muktsar')
g=gadm('IND'); n2={sq(d):d for d in D}; IDg={k:n2[v[0]] for k,v in g.items() if v[1]=='Punjab'}
IDb={k:v[0] for k,v in gid.items() if v[0] in pop}
def load(fn,ids):
    S=defaultdict(dict)
    for r in csv.reader(open(fn)):
        if r[2] in ids: S[(r[1],r[3])][ids[r[2]]]=float(r[4])
    return S
def model(S,ids):
    K=np.array([[S[('IN',f)].get(o,0) for o in D] for d in D for f in [next(k for k,v in ids.items() if v==d)]])  # rows d, cols o
    P=np.array([pop[d] for d in D])
    def fit(key,rng=None):
        s=np.array([S[key].get(d,0) for d in D]); raw=s*P/ (s*P).sum()
        A=np.c_[K,K.mean(0).min()*np.ones(len(D))*1.0]; w=1/np.maximum(s,s.max()*.05)
        x,_=nnls(A*w[:,None],s*w); m=x[:-1]; fitv=A@x
        return s,raw,m/m.sum() if m.sum() else m,np.sqrt(np.mean((fitv/s-1)**2)) if s.min()>0 else np.nan
    return fit
def agg(v): return {r:round(100*sum(v[i] for i,d in enumerate(D) if reg[d]==r)) for r in R}
if __name__=='__main__':
    Sg,Sb=load('punjab.csv',IDg),load('punjab_gb.csv',IDb); fg,fb=model(Sg,IDg),model(Sb,IDb)
    gb={x['properties']['shapeID']:x['properties']['shapeName'] for c in('GBR','NZL','AUS') for x in json.load(open(f'gb_{c}.json'))['features']}
    N={k:v for c in('USA','CAN','ITA','AUS') for k,v in gadm(c).items()}
    want={'CA':['Peel','GreaterVancouver','FraserValley','Toronto','Edmonton','Calgary','Winnipeg','Waterloo','Montr'],'US':['Queens','Sutter','Fresno','Kern','Alameda','SantaClara','Sacramento','SanJoaquin','King','Nassau','Middlesex','Marion','Yuba','Stanislaus'],'IT':['Brescia','Latina','ReggioNell','Mantua','Mantova','Cremona']}
    for key in Sg:
        n=N.get(key[1]); 
        if n and key[0] in want and any(n[0].startswith(w) and (w not in('King','Middlesex','Marion','Nassau','Queens') or n[1] in('Washington','NewJersey','Indiana','NewYork')) for w in want[key[0]]):
            s,raw,m,e=fg(key); print(key[0],n[0],n[1],'max',int(s.max()),'raw',agg(raw),'dec',agg(m),'err %.2f'%e,[(D[i],round(100*m[i])) for i in np.argsort(-m)[:5]])
    for key in Sb:
        if gb.get(key[1]) in('Hounslow','Ealing','Hillingdon','Slough','Wolverhampton','Sandwell','Birmingham','Gravesham','Redbridge','Barking and Dagenham','Leicester','Coventry','Papatoetoe','Kent','Derby','Bradford','Papakura Local Board Area','Manurewa Local Board Area','Newham') or 'toetoe' in gb.get(key[1],''):
            s,raw,m,e=fb(key); print(key[0],gb[key[1]],'max',int(s.max()),'raw',agg(raw),'dec',agg(m),'err %.2f'%e,[(D[i],round(100*m[i])) for i in np.argsort(-m)[:5]])
