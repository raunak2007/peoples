exec(open('mp.py').read().split("\nprint('reference'")[0])
D=json.load(open('mnn.json')); A={'CD3':(103,),'CD1-2':(101,102),'rest':[int(c) for c in D if c!='103']}
allm=co('36061'); c3=pu(4103); r=allm[allm.P!=3604103]
for n,x,k in(('CD3',c3,A['CD3']),('Rest',r,A['rest']),('CD1-2',pu(4101),A['CD1-2'])):
    y=[sum(D.get(str(c),{}).get(s,0) for c in k) for s in S]; T,e,m,_=ad(x); q=fs.fit(y[:8])[1]; F,G=free(y); print(n,T,'C raw %.3f corr %.3f±%.3f'%(e[0],e[1],m[1]),'names',sum(y),y[:8],'nonCant Fuj',q.round(2),'F',round(q[1]*(1-e[1]),3),'names-only F',F.round(2),'G',G.round(2))
tot=.2*79050
for fr in(0,.03,.05,.08): print('rest F',fr,'-> CD3 F %.2f'%((tot-fr*(79050-30219))/30219))
