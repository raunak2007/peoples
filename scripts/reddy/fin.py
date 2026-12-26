import json,glob,numpy as np
from collections import Counter,defaultdict
src=open('an.py').read(); exec(src[:src.index('E=json.load')])
E=json.load(open('den.json')); Z=E['zip']
def tally(it):
    H=defaultdict(dict); ir=0; unk=0
    for c,h,z,g in it:
        k=Z.get(z)
        if not k: unk+=1; continue
        if c=='R' and g in A: ir+=1; continue
        H[k][h]=1 if c in 'RM' or H[k].get(h) else 0
    N={k:np.array([sum(v.values()),len(v)]) for k,v in H.items()}; print('irish dropped',ir,'no county',unk,'total reddy/all',sum(N.values())); return N
fd=[x for f in glob.glob('out/*.json') for x in json.load(open(f))[1]]; np_=json.load(open('npi.json'))
D=tally((c,h,z,g) for c,h,z,s,g in fd); P=tally((c,h,z,g) for c,h,z,s,g,y in np_)
P1=tally((c,h,z,g) for c,h,z,s,g,y in np_ if y<'2015'); P2=tally((c,h,z,g) for c,h,z,s,g,y in np_ if y>='2015')
O=np.array([0,0]); base=lambda N:(lambda s:s[0]/s[1])(sum(N.values()))
G={c:[c] for c in E['tel']}; G['PGH']=['42003','42007','42019','42125','42129']; 
G['DFW']=['48085','48113','48121','48439']; G['ATL']=['13117','13121','13135','13067','13089']; G['HOU']=['48201','48157','48339']; G['CHI']=['17031','17043','17097','17197','17089']; G['BAYs']=['06085','06001','06013','06081']; G['NNJ']=['34023','34035','34021','34017','34027','34003','34013','34039','34025']; G['DC']=['51107','51059','24031','24027','51153']; G['SEA']=['53033','53061']; G['BOS']=['25017','25021','25027','25025']; G['PHL']=['42029','42091','42045','42017','42101']; G['DET']=['26125','26163','26099','26161'];G['AUS']=['48491','48453'];G['RDU']=['37183','37063','37135'];G['CLT']=['37119','37025','45091','37179'];G['COL']=['39049','39041'];G['STL']=['29189','29183','29510'];G['TPA']=['12057','12103','12101']
nm=lambda k:E['name'].get(k,k)
dbs,pbs=base(D),base(P); print('bases',dbs,pbs)
g=lambda N,k:sum((N.get(c,O) for c in G[k]),O)
def row(k):
    d,p=g(D,k),g(P,k); n=d[1]+p[1]; r=d[0]+p[0]; ex=d[1]*dbs+p[1]*pbs; q=r/n; return d,p,n,r/ex*100,128*(q*(1-q)*n)**.5/ex
ks=[c for c in sorted(E['tel'],key=lambda c:-E['tel'][c])[:75] if c[:2]!='09' and g(D,c)[1]+g(P,c)[1]>=40]
m=[k for k in ks if g(D,k)[1]>=25 and g(P,k)[1]>=25]
a=np.array([g(D,k)[0]/g(D,k)[1] for k in m]); b=np.array([g(P,k)[0]/g(P,k)[1] for k in m]); print('n',len(m),'corr donor vs npi',np.corrcoef(a,b)[0,1])
x=np.array([row(k)[3] for k in ks]); s=np.array([row(k)[4]/1.28 for k in ks]); w=1/s**2; mu=(w*x).sum()/w.sum(); Q=(w*(x-mu)**2).sum(); t2=max(0,(Q-len(x)+1)/(w.sum()-(w**2).sum()/w.sum())); print('county Q',Q,len(x),'true sd',t2**.5)
for name,S in(('METRO',[k for k in G if not k[0].isdigit()]),('COUNTY',ks+[c for c in('06073','42003') if c not in ks])):
    print(name)
    for k in sorted(S,key=lambda k:-row(k)[3]):
        d,p,n,i,e=row(k); y1,y2=g(P1,k),g(P2,k); se=e/1.28; sh=mu+(i-mu)*t2/(t2+se**2)
        print(f"{nm(k):<20}{k:<6} tel {sum(E['tel'].get(c,0) for c in G[k]):>6.0f} donor {d[0]}/{d[1]} npi {p[0]}/{p[1]} | idx {i:.0f} ±{e:.0f} shrunk {sh:.0f} | donor {100*d[0]/max(d[1],1)/dbs:.0f} npi {100*p[0]/max(p[1],1)/pbs:.0f} | npi early {100*y1[0]/max(y1[1],1):.0f}% late {100*y2[0]/max(y2[1],1):.0f}%")
