exec(open('rm.py').read().split("\nif __name__=='__main__'")[0])
D2,_=json.load(open('bmq.json')); town=lambda t:[sum(D2.get(k,{}).get(s,0) for k in t.split()) for s in S[:8]]
BR='40 244 336 65 133 220 266 50 285 307'; pm=lambda *ps:d[d.P.isin([2500000+p for p in ps])]
nf,mx=co('25021'),co('25017'); print('norfolk pumas',sorted(set(nf.P)),'middlesex',sorted(set(mx.P)))
Z={'Quincy':(pm(903),'243'),'Braintree, Randolph, Norwood':(pm(904,905),BR),'Rest of Norfolk County':(nf[~nf.P.isin([2500903,2500904,2500905])],'46 189 73 199 317 335'),
'Malden, Medford':(pm(609),'165 176'),'Rest of Middlesex County':(mx[mx.P!=2500609],'2 330 67 37 288 315 198 333 155 48 342 23 347 178 246 344 274 93 49 314 10 26 207 308 100 160 56')}
O={}
for k,(x,t) in Z.items():
    c,m,n=cant(x); y=town(t); f=fs.foochow_share(y,round(c,3)); O[k]=dict(C=round(c,3),m=m,F=f,names=y); print(k,sp(x).PWGTP.sum(),n,'C %.3f±%.3f F %.3f'%(c,m,f),fs.fit(y)[1].round(2),y)
json.dump(O,open('maz.json','w'))
