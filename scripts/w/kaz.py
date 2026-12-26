exec(open('skf.py').read().split("\nif __name__")[0])
W=co('53033'); p=lambda *q:W[W.P.isin([5323300+x for x in q])]
K2={k:v[1] for k,v in K.items()}; ks=list(K2); SE,RN,KT=ks[0],ks[7],ks[8]; SH=ks[6]
z={'Southeast and West Seattle':((12,13),K2[SE]),'Renton, Tukwila, Burien':((10,11),K2[RN]),'Kent, Auburn, Federal Way':((6,7,8,9),K2[KT]),'Shoreline, Bothell, Woodinville':((1,2),K2[SH]),
'Rest of King County':((3,4,5,14,15,16,17,18),' '.join(K2[k] for k in ks if k not in(SE,RN,KT,SH)))}
O={}
for k,(q,t) in z.items():
    x=p(*q); c,m,n=cant(x); y=nm(KD,t)[:8]; f=fs.foochow_share(y,round(c,3)); O[k]=dict(C=round(c,3),m=m,F=f,names=y); print(k,sp(x).PWGTP.sum(),n,'C %.3f±%.3f F %.3f'%(c,m,f),fs.fit(y)[1].round(3),y)
s=[sum(v) for v in zip(*[o['names'] for o in O.values()])]; print('county',s,fs.foochow_share(s,.35),fs.fit(s)[1].round(3)); json.dump(O,open('kaz.json','w'))
