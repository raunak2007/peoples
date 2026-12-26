from q import *
import sys,time
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split(); SS=set(S)
U='https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query'
T=[243,40,244,189,336,46,199,317,50,266,220,335,73,49,274,176,165,93,178,207,314,308,26,10,155,23,48,344,347,2,330,67,288,315,333,100,198,160,56,37]
def cnt(t): return t,get(U,{'f':'json','where':f'TOWN_ID={t}','returnCountOnly':'true'},25).get('count')
def page(j):
    t,o=j
    for _ in range(3):
        r=get(U,{'f':'json','where':f'TOWN_ID={t}','outFields':'OWNER1','returnGeometry':'false','orderByFields':'OBJECTID','resultOffset':o,'resultRecordCount':2000},20)
        if 'features' in r:
            c=Counter();m=Counter();y=Counter()
            for x in r['features']:
                a=x['attributes']; n=(a['OWNER1'] or '').upper().replace(',',' ').split(); 0
                if n and n[0] in SS: c[n[0]]+=1
            return t,c,m,y,len(r['features'])
    return t,None,None,None,0
if __name__=='__main__':
    t0=time.time()
    with ThreadPoolExecutor(5) as e:
        C=dict(e.map(cnt,T)); J=[(t,o) for t in T for o in range(0,C[t] or 0,2000)]; print('records',sum(v or 0 for v in C.values()),'pages',len(J)); print('counts',round(time.time()-t0),C,flush=True); R=[]
        for r in e.map(page,J):
            R.append(r)
            if len(R)%25==0: print(len(R),round(time.time()-t0),flush=True)
            if time.time()-t0>95: print('stopping early'); e.shutdown(wait=False,cancel_futures=True); break
    D={}
    for t in T:
        P=[r for r in R if r[0]==t]; c=sum((r[1] for r in P if r[1]),Counter()); m=sum((r[2] for r in P if r[2]),Counter()); y=sum((r[3] for r in P if r[3]),Counter()); got=sum(r[4] for r in P)
        D[t]=dict(city=m.most_common(1)[0][0] if m else None,c=c); print(t,D[t]['city'],got,'of',C[t],'FY',y.most_common(2),'names',sum(c.values()))
    json.dump(D,open('bmp.json','w')); print(round(time.time()-t0),'s')
