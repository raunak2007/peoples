import pandas as pd,numpy as np,glob
q=pd.read_pickle('q.pkl'); d=pd.concat([pd.read_pickle(f) for f in glob.glob('p/*.pkl')],ignore_index=True); w='PWGTP'
C={'Chinese':[(43,4000)],'Taiw':[(44,4005)],'Indian':[(38,4015)],'Korean':[(49,4003)],'Viet':[(57,4014)],'Filip':[(45,4008)],'Pak/Bang':[(54,4019),(39,4016)],'Japan':[(48,4002)],'Hmong/Camb/Lao':[(46,4001),(42,4007),(50,4010)]}
d['g']=''
for g,L in C.items():
    for a,b in L: d.loc[(d.RAC2P19==a)|(d.RAC2P24==b),'g']=g
d['as']=(d.RAC1P==6)&(d.HISP==1); d.loc[d['as']&(d.g==''),'g']='Other/multi'
U=d[(d.SCHG==15)&d.AGEP.between(17,25)&~d.RELSHIPP.isin([25,26,27,30,32])]
def e(k,ctl):
    x=U[(U.k==k)&(U.SCH==(2 if ctl==1 else 3))]; dom=x[x.CIT<5]; a=dom[dom['as']]; intl=x[(x.CIT==5)&x['as']]; return x,dom,a,intl
if __name__=='__main__':
    R=[]
    for r in q[(q.shc>=65)&(q.EFTOTLT>=3000)].itertuples():
        x,dom,a,i=e(r.k,r.CONTROL)
        if len(a)<40: continue
        W=a[w].sum(); ne=W**2/(a[w]**2).sum()/1.3; s={g:100*a[w][a.g==g].sum()/W for g in list(C)+['Other/multi']}
        ip=r.EFASIAT/(r.EFTOTLT-r.EFNRALT)*100; R.append((r.asp,r.INSTNM,r.EFTOTLT,r.shc,ip,100*W/dom[w].sum(),x[w].sum(),len(a),164.5*np.sqrt(.21/ne),s))
    print('name | undergrad | campus share of zone | IPEDS asian (domestic) vs census | zone undergrads | n | moe')
    for r in sorted(R,key=lambda r:-r[0]): print(f"{r[1][:44]:44s} {r[2]:6.0f} dom{r[3]:4.0f} asian {r[0]:.0f} | {r[4]:.0f} vs {r[5]:.0f} | zone {r[6]:.0f} n{r[7]} ±{r[8]:.0f} |",' '.join(f'{k} {v:.0f}' for k,v in r[9].items()))
    print('corr share',np.corrcoef([r[4] for r in R],[r[5] for r in R])[0,1])
