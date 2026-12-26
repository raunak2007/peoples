import json,numpy as np,csv,sys
from collections import Counter,defaultdict
import sn
N='DHILLON VIRK SANDHU BHULLAR HEER PANNU GILL SIDHU BRAR DHALIWAL DHINDSA CHAHAL RANDHAWA KANG SOHAL BAINS CHEEMA BAJWA KAHLON'.split()
D=dict(
Ambala=[2822,438,6349,343,2744,138,3475,3207,245,2915,1779,3471,735,2250,193,1771,289,428,0],
Ludhiana=[6317,1196,4258,2382,1432,480,11899,13194,32,12145,1044,5452,1683,331,1255,554,3008,207,0],
Firozpur=[5602,1380,8979,3007,1058,896,26192,49194,32256,15658,0,1711,973,2168,123,34,751,238,153],
Patiala=[9827,179,7814,3606,1485,802,10877,41999,0,19556,7710,21674,4047,0,1611,814,1003,1523,41],
Nabha=[3717,0,1791,1634,147,20,4483,12115,4,6628,804,1830,559,69,293,539,30,0,8],
Jind=[538,0,1138,1111,0,0,928,604,2189,352,313,2175,251,0,0,382,52,0,0],
Faridkot=[2122,423,2510,308,186,0,2375,0,14821,1326,1,712,0,0,0,0,0,0,0],
MalerKotla=[664,27,1070,249,0,0,387,0,0,1071,152,2631,335,0,20,43,609,0,0],
Jalandhar=[2219,1125,7930,676,2004,0,5188,3210,7,3562,1833,2001,1881,5075,1550,4310,1354,568,63],
Hoshiarpur=[2334,680,5314,551,4048,0,2124,388,32,1110,0,1664,2031,3273,1708,11737,0,0,0],
Kapurthala=[0,255,1585,347,147,0,670,1231,0,1994,0,1459,755,22,280,391,0,132,424],
Amritsar=[15721,1162,24047,433,1069,5298,30737,5424,702,1968,0,4558,20103,3531,2932,19,1119,1177,1155],
Gurdaspur=[1136,1687,4996,192,966,1884,3593,2881,0,2259,255,3627,13030,424,796,3330,1350,1851,7376],
Lahore=[3626,6164,42208,9711,391,247,7740,10459,101,1955,0,699,1166,744,942,565,89,1772,219])
RG={'Malwa':['Ambala','Ludhiana','Firozpur','Patiala','Nabha','Jind','Faridkot','MalerKotla'],'Doaba':['Jalandhar','Hoshiarpur','Kapurthala'],'Majha':['Amritsar','Gurdaspur']}
R=list(RG); K=[n for n in N if n!='BRAR']  # Sidhu+Brar merged
def theta(lahore=0,dbl=False,ambala=1):
    T=[]
    for r in R:
        v=sum(np.array(D[d],float)*(ambala if d=='Ambala' else 1) for d in RG[r])
        if r=='Malwa' and dbl: v[N.index('BRAR')]-=32256
        if r=='Majha': v=v+lahore*np.array(D['Lahore'],float)
        v[N.index('SIDHU')]+=v[N.index('BRAR')]; v=np.delete(v,N.index('BRAR')); v=v/v.sum()+.002; T.append(v/v.sum())
    return np.array(T)
def mix(x,T,n0=3,it=400):
    w=np.ones(3)/3
    for _ in range(it): r=w[:,None]*T; w=(r/r.sum(0)*x).sum(1)+n0/3; w/=w.sum()
    return w
def boot(x,T,B=300):
    g=np.random.default_rng(0); x=x.astype(int); return np.percentile([mix(g.multinomial(x.sum(),x/x.sum()),T) for _ in range(B)],[10,90],axis=0)
vec=lambda c:np.array([c[k]+(c['BRAR'] if k=='SIDHU' else 0) for k in K],float)
if __name__=='__main__':
    T=theta(); print('profile lean Malwa/Doaba/Majha'); 
    for i in np.argsort(-T.max(0)/T.mean(0)): print(K[i],(100*T[:,i]).round(1),end='; ')
    print('\nPUNJAB CHECK: candidates from each region, estimated mix')
    for r in R: x=vec(sn.C[r]); print(r,int(x.sum()),(100*mix(x,T)).round(),'lahore .5',(100*mix(x,theta(.5))).round(),'dbl',(100*mix(x,theta(0,True))).round())
    x=sum(vec(sn.C[r]) for r in R); print('all',x.sum(),(100*mix(x,T)).round(),'true',[round(100*vec(sn.C[r]).sum()/x.sum()) for r in R])
    S={tuple(y) for f in('audt','de') for y in json.load(open(f'../pb/d_{f}.json'))}
    C=defaultdict(set)
    for l,f,c,p,z in S:
        c=c.replace('.',''); C[(c,p)].add((l,f))
        if z[:3] in('M9W','M9V'): C[('Rexdale','ON')].add((l,f))
        if p=='BC' and z[:2]=='V3' and c in('DELTA','NORTH DELTA'): C[('N DELTA','BC')].add((l,f))
        if z in('T3J','T1Y'): C[('Calgary NE','AB')].add((l,f))
        if z in('T6T','T6K','T6L'): C[('Edm MillWoods/Meadows','AB')].add((l,f))
    print('\ncity, names used (all clan), est [80%], alt settings')
    J=Counter()
    for (c,p),s in C.items(): J[(c,p)]=len(s)
    for (c,p) in [k for k,v in J.most_common(24)]+[k for k in J if k[0] in('Rexdale','N DELTA','Calgary NE','Edm MillWoods/Meadows','RICHMOND','CALEDON') and J[k]>60]:
        x=vec(Counter(l for l,f in C[(c,p)])); 
        if x.sum()<60: continue
        m=mix(x,T); b=boot(x,T); al=[(100*mix(x,t)).round().astype(int).tolist() for t in(theta(.5),theta(0,True),theta(0,False,.3))]
        cc=Counter(l for l,f in C[(c,p)]); dj=sum(cc[k] for k in('JOHAL','SANGHA','SAHOTA','PUREWAL','DOSANJH','SANGHERA','ATWAL','BASRA','HAYER','DHESI','SAMRA','THANDI')); 
        print(c,p,int(x.sum()),(100*m).round().astype(int),(100*b[0]).round().astype(int),(100*b[1]).round().astype(int),'|',al,'| Doaba-type names not in 1881 %',round(100*dj/sum(cc.values())))
