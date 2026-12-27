import re
s=open('mxt.py').read().split("def row(")[0]; exec(s)
import numpy as np
M={'Lubbock':'48303','Corpus':'48355','San Antonio':'48029 48091 48187 48493 48013','Midland-Odessa':'48329 48135','Austin':'48453 48491 48209','El Paso':'48141','Laredo':'48479','RGV':'48215 48061','Houston':'48201 48157 48339 48039 48167','Dallas-FW':'48113 48085 48121 48439 48139 48257 48251','Chicago':'17031 17043 17089 17097 17111 17197 17093','Lake IN':'18089','TEXAS':None}
B=[0,1969,1979,1989,1999,2009,2030]
for n,c in M.items():
    F=m[(m.POBP==303)&((m.STATE==48) if c is None else m.c.isin(c.split()))].sort_values('YOEP'); W=F[w].sum(); ne=W**2/(F[w]**2).sum()/1.8; cu=F[w].cumsum().to_numpy()/W; h=1.645*.5/np.sqrt(ne); g=lambda q:int(F.YOEP.to_numpy()[np.searchsorted(cu,q)])
    p=[100*F[w][(F.YOEP>a)&(F.YOEP<=b)].sum()/W for a,b in zip(B,B[1:])]
    print(n,f'{W/1e3:.0f}k n{len(F)} med {g(.5)} ({g(.5-h)}-{g(.5+h)})',[round(x) for x in p],'maxmoe %.0f'%(164.5*np.sqrt(.25*.75/ne)),'na',int(F.YOEP.isna().sum()),'natz',round(100*F[w][F.CIT==4].sum()/W))
