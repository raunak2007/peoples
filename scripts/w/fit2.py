import re,json,numpy as np
src=open('six.py').read(); exec(src[:src.index("D=json.load")])
T=json.load(open('npi.json')); T['Boston homes']=[62,416,213,531,504,305,250,421,141,114,49,33,17,17,125,126,52,46]
c=json.load(open('cook.json'))
if all(isinstance(v,int) for m in c for v in c[m]): T['Cook homes']=[a+b for a,b in zip(c['first'],c['last'])]
# ACS Cantonese share of named Chinese languages; blank where the area mixes counties
C={'MD Montgomery':.25,'VA Fairfax area':.33,'Boston+Quincy area':.64,'Boston homes':.63,'Chicago':.66,'Cook homes':.66,'NJ Middlesex/Somerset':.33,'Seattle+Eastside':.48,'Atlanta area':.29,'check Queens':.39,'check Philadelphia':.55,'check Irvine/OC':.26,'MD Howard/Baltimore':.48}
print('raw fit % 50 (5-95): Fuzhou, Guangdong, Taiwan, Shanghai, North, Inland || of non-Taiwanese Chinese: Cant, Fuj, SH, North, Inland')
for k,y in T.items():
    y=np.array(y,float); x=fit(y); q=np.percentile(x,[5,50,95],0)*100
    g=x[:,[0,3,4,5]]; g=np.median(g/g.sum(1,keepdims=True),0); g/=g.sum()
    print(f"{k:22s} n={int(y.sum()):5d} Z/Zh={y[0]/y[1]:.2f} ",' '.join('%2.0f(%.0f-%.0f)'%(q[1,i],q[0,i],q[2,i]) for i in range(6)),'||',round(100*C[k]),(g*(1-C[k])*100).round().astype(int))
