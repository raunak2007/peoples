exec(open('nya.py').read().split("\nif __name__")[0])
J=json.load(open('nyn.json')); own=lambda c:[sum(J[str(k)].get(s,0) for k in c) for s in S]
A={'QUEENS':(),'Flushing, Murray Hill, Whitestone':(407,),'Bayside, Auburndale, Douglaston':(411,),'Fresh Meadows, Hillcrest':(408,),'Elmhurst, Corona':(404,),'Forest Hills, Rego Park':(406,),'Woodside, LIC, Astoria':(401,402),'Jackson Heights':(403,),'Ridgewood, Maspeth, Middle Village':(405,),'Richmond Hill, Ozone Pk, Howard Bch':(409,410),'SE Queens, Rockaways':(412,413,414),
'BROOKLYN':(),'Sunset Park':(307,),'Borough Park, Kensington':(312,),'Bay Ridge, Dyker Heights':(310,),'Bensonhurst, Bath Beach':(311,),'Sheepshead Bay, Gravesend, Coney I':(315,313),'Flatbush, E Flatbush, Canarsie':(314,317,318),'North and central':(301,302,303,304,305,306,308,309,316)}
ALL={'QUEENS':range(401,415),'BROOKLYN':range(301,319)}
def free(y):
    keep=[i for i in range(18) if S[i]!='SUN']; y=np.array(y,float)[keep]; r=np.random.default_rng(0); AA=P[:,keep]*np.exp(r.normal(0,.2,(400,6,len(keep)))); g=ns['nn'](AA,r.poisson(np.maximum(y,.3),(400,len(y)))+.3); g/=g.sum(1,keepdims=True); return np.percentile(g[:,0]/g[:,[0,1,3,4,5]].sum(1),[5,50,95]),np.percentile(g[:,1]/g[:,[0,1,3,4,5]].sum(1),[5,50,95])
for k,c in A.items():
    c=c or ALL[k]; ps=tuple({3:4300,4:4400}[q//100]+q%100 for q in c); x=pu(*ps); y=own(c); s=x[x.LANP.isin([1970,2000,2050])]; ct,m,n=cant(x)
    B=lambda q:q; print('##',end=''); line(k,ps); lo,mid,hi=fs.fit(y[:8])[1]; f=mid*(1-ct)
    print('    only-Chinese %.2f | Zheng/Zhang %.2f | PR-method Fujian %.0f (%.0f-%.0f) | cant x non-Fuj:'%((s.LANP==1970).mul(s.PWGTP).sum()/s.PWGTP.sum(),y[0]/max(y[1],1),100*f,100*lo*(1-ct),100*hi*(1-ct)),end=' ')
    F,Gd=free(y); print('names-only Fuj %.0f(%.0f-%.0f) Guangdong %.0f(%.0f-%.0f)'%(*(100*F[[1,0,2]]),*(100*Gd[[1,0,2]]))); go('      ',x,y,f,True)
