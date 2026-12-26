import sys,json,numpy as np; sys.path.insert(0,'~/oss/peoples/scripts')
import foochow_surnames as f
from concurrent.futures import ProcessPoolExecutor
S=f.SURNAMES
def ld(p):return json.load(open(p))
def go(kv):
    k,y=kv; r=np.random.default_rng(1); y=np.array(y,float); a=[];b=[]
    for _ in range(400):
        z=np.array(r.poisson(y),float); w=1/np.sqrt(np.maximum(z,5)+(.08*z)**2)
        p=f.PROFILES*np.exp(r.normal(0,.2,f.PROFILES.shape)); x=f._nnls(p.T*w[:,None],z*w); a.append(x[0]/x.sum()); b.append(x[0]/max(x[0]+x[1]+x[3],1e-9))
    P=lambda v:'%3.0f (%.0f-%.0f)'%tuple(np.percentile(v,[50,5,95])*100)
    return f"{k:30s} n={int(y.sum()):5d} Zheng/Zhang={y[0]/max(y[1],1):.2f} all: {P(a):14s} nonCant: {P(b)}  {y.astype(int).tolist()}"
if __name__=='__main__':
    T=ld('three.json'); hc=ld('hc.json'); fl=ld('fl.json')
    col=lambda n,keep=None:[sum(v for k,v in T[f'{n}|{s}'].items() if keep is None or keep(k)) for s in S]
    H=lambda zs:[sum(hc[s].get(z,0) for z in zs.split()) for s in S]
    se='77017 77034 77061 77075 77087 77089 77033 77048 77012 77023 77021 77051'; cl='77058 77059 77062 77598'; pa='77502 77503 77504 77505 77506 77536 77571'
    c58={s:(T['fl58|LIU'] if s=='LIU' else fl[f'58|{s}']) for s in S}
    A={'Lehigh County':col('lehigh'),'  Allentown city':col('allen'),'  Lehigh outside Allentown':col('lehigh',lambda k:k!='02'),
     'Orange FL all owners':[sum(c58[s].values()) for s in S],'Orange FL homestead':col('fl58h'),'Osceola FL':[sum(fl[f'59|{s}'].values()) for s in S],'Seminole FL':[sum(fl[f'69|{s}'].values()) for s in S],
     'Harris TX':[sum(hc[s].values()) for s in S],'  SE Houston city':H(se),'  Clear Lake':H(cl),'  Pasadena/DeerPk/LaPorte':H(pa),'  SE all three':H(se+' '+cl+' '+pa),'  77036 Chinatown':H('77036'),'  77493 Katy':H('77493'),
     'ref Queens':f.COUNTIES['Queens County, NY'],'ref Philadelphia':f.COUNTIES['Philadelphia County, PA'],'ref Cook':f.COUNTIES['Cook County, IL'],'ref CT':f.CT}
    zs={k for s in S for k in T[f'fl58h|{s}']}; top=sorted(zs,key=lambda z:-sum(T[f'fl58h|{s}'].get(z,0) for s in S))[:8]
    for z in top: A['  Orlando homestead '+str(z)[:5]]=[T[f'fl58h|{s}'].get(z,0) for s in S]
    with ProcessPoolExecutor(6) as e:
        for l in e.map(go,A.items()): print(l)
