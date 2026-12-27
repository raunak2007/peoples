import pandas as pd,numpy as np
src=open('nop.py').read(); exec(src[:src.index("d=pd.concat")])
R=pd.read_pickle('wcagg.pkl'); R['c']=R.k.map(cty)
T=R.groupby('k').W.sum(); F=R[R.o==2].set_index('k'); L=R[R.o==0].set_index('k'); N=R[R.o==1].set_index('k')
D=pd.DataFrame({'nm':[nm.get(k,str(k)) for k in F.index],'c':F.c,'far':100*F.W/T.reindex(F.index),'near':100*N.W.reindex(F.index).fillna(0)/T.reindex(F.index),'ba':100*F.ba/F.W,'hs':100*F.hs/F.W,'wc':100*F.wc/F.e,'pr':100*F.prof/F.e,'earn':F.earn,'mil':100*F.mil/F.W,'nw':100*F.nw/F.W,'bl':100*F.bl/F.W,'his':100*F.his/F.W,'emp':100*F.e/F.W,'n':F.n,'W':F.W,'lba':100*L.ba/L.W,'lwc':100*L.wc/L.e,'top':F.top},index=F.index)
D['st']=D.index//100000; D['moe']=164.5*np.sqrt((D.wc/100)*(1-D.wc/100)/((F.W**2/F.W2)/1.5*F.e/F.W))
print('PUMA quantiles far',D.far.quantile([.25,.5,.75,.9]).round().tolist(),'wc',D.wc.quantile([.5,.75,.9,.95]).round().tolist(),'ba',D.ba.quantile([.05,.1,.25,.5]).round().tolist())
f=lambda r:f'{r.nm[:92]} | far {r.far:.0f} near {r.near:.0f} | BA {r.ba:.0f} (loc {r.lba:.0f}) HS- {r.hs:.0f} WC {r.wc:.0f}±{r.moe:.0f} (loc {r.lwc:.0f}) prof {r.pr:.0f} earn {r.earn/1e3:.0f} emp {r.emp:.0f} mil {r.mil:.0f} | w{r.nw:.0f} b{r.bl:.0f} h{r.his:.0f} | n{r.n} {r.W/1e3:.0f}k | {r.top}'
for th,lab in((40,'far>=40'),(30,'30-40')):
    x=D[(D.far>=th)&(D.far<(200 if th==40 else 40))&(D.n>=150)&(D.mil<5)].sort_values('wc',ascending=False); print('\n##',lab,len(x)); [print(' ',f(r)) for _,r in x.head(38 if th==40 else 22).iterrows()]
# county-level
def ag(x): 
    return pd.Series({c:x[c].sum() for c in('W','ba','hs','wc','e','prof','mil','n')}|{'earn':np.average(x.earn.fillna(x.earn.mean()),weights=x.W)})
G=R[R.o==2].groupby('c').apply(ag); tot=R.groupby('c').W.sum(); G['far']=100*G.W/tot; G['wcs']=100*G.wc/G.e; G['bas']=100*G.ba/G.W; G['ms']=100*G.mil/G.W
import re
names={}
for k,c in cty.items(): names.setdefault(c,nm.get(k,''))
x=G[(G.far>=30)&(G.n>=500)&(G.ms<5)].sort_values('wcs',ascending=False); print('\nCOUNTY (majority) far>=30',len(x))
for c,r in x.head(30).iterrows(): print(' ',c,names.get(c,'')[:70],f'far {r.far:.0f} BA {r.bas:.0f} WC {r.wcs:.0f} earn {r.earn/1e3:.0f} n{r.n:.0f} {r.W/1e3:.0f}k')
# volume of non-BA far movers in wc by county
x=G.sort_values('wc',ascending=False).head(12); print('\nmost wc far-oos workers'); [print(' ',c,names.get(c,'')[:50],f'{r.wc/1e3:.0f}k far {r.far:.0f} WC {r.wcs:.0f} BA {r.bas:.0f}') for c,r in x.iterrows()]
# where far movers are MORE working class than locals
x=D[(D.far>=25)&(D.n>=150)&(D.mil<5)].assign(g=lambda z:z.wc-z.lwc).sort_values('g',ascending=False); print('\nmore wc than locals'); [print(' ',f(r)) for _,r in x.head(12).iterrows()]
