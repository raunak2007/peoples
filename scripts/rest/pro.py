import pandas as pd,numpy as np
s2=open('wc2.py').read(); exec(s2[:s2.index("print('PUMA quant")])
ab=dict(zip([1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56],'AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()))
tp=lambda s:' '.join(ab[int(z.split(':')[0])]+z.split(':')[1] for z in s.split())
D['pm']=164.5*np.sqrt((D.pr/100)*(1-D.pr/100)/((F.W**2/F.W2)/1.5*F.e/F.W)); D['lpr']=100*L.prof/L.e
f=lambda r:f'{r.nm[:95]} [{ab[r.st]}] | far {r.far:.0f} near {r.near:.0f} | prof {r.pr:.0f}±{r.pm:.0f} (loc {r.lpr:.0f}) BA {r.ba:.0f} (loc {r.lba:.0f}) earn {r.earn/1e3:.0f} mil {r.mil:.0f} | n{r.n} {r.W/1e3:.0f}k | {tp(r.top)}'
x=D[(D.far>=40)&(D.n>=150)&(D.mil<5)].sort_values('pr',ascending=False); print('far>=40',len(x)); [print(' ',f(r)) for _,r in x.head(40).iterrows()]
x=D[(D.far>=40)&(D.n>=150)&(D.mil<5)].assign(g=lambda z:z.pr-z.lpr).sort_values('g',ascending=False); print('\nbiggest gap vs locals'); [print(' ',f(r)) for _,r in x.head(14).iterrows()]
