import json,numpy as np
src=open('six.py').read(); exec(src[:src.index("D=json.load")])
a=json.load(open('npi2.json')); b=json.load(open('npi3.json')); D=json.load(open('dre.json'))['county']; n1=json.load(open('npi.json'))
T={k:a[k][:8]+b[k] for k in('Pittsburgh','San Diego')}
T['SD licences']=[D['SAN DIEGO'].get(s,0) for s in S]; T['SD both']=[x+y for x,y in zip(T['San Diego'],T['SD licences'])]
T['Irvine/OC registry']=n1['check Irvine/OC']; T['Orange Co licences']=[D['ORANGE'].get(s,0) for s in S]
C={'Pittsburgh':265/1720,'San Diego':4510/11960,'SD licences':4510/11960,'SD both':4510/11960,'Irvine/OC registry':.26,'Orange Co licences':.26}
print('cols: Fuzhou Guangdong Taiwan Shanghai North Inland | non-Taiwanese: Cant Fuj SH North Inland')
for k,y in T.items():
    y=np.array(y,float); x=fit(y); g=x[:,[0,3,4,5]]; g=g/g.sum(1,keepdims=True)
    q=np.percentile(x,[5,50,95],0)*100; G=np.percentile(g,[5,50,95],0)*100*(1-C[k]); m=np.median(g,0); m=m/m.sum()*100*(1-C[k])
    comb=g[:,2]+g[:,3]; cq=np.percentile(comb,[5,50,95])*100*(1-C[k])
    print(k,'n=',int(y.sum()),y.astype(int).tolist()); print('   raw',' '.join('%.0f(%.0f-%.0f)'%(q[1,i],q[0,i],q[2,i]) for i in range(6)))
    print('   out C=%.0f'%(C[k]*100),' '.join('%.0f(%.0f-%.0f)'%(m[i],G[0,i],G[2,i]) for i in range(4)),'North+Inland %.0f(%.0f-%.0f)'%(cq[1],cq[0],cq[2]))
