import pandas as pd,numpy as np,glob,os
from concurrent.futures import ProcessPoolExecutor
src=open('nop.py').read(); exec(src[:src.index("d=pd.concat")]); w='PWGTP'
A='''1:12 13 28 47|2:|4:6 8 32 35 49|5:22 28 29 40 47 48|6:4 32 41|8:4 20 31 35 40 49 56|9:25 36 44|10:24 34 42|11:24 51|12:1 13|13:1 12 37 45 47|15:|16:30 32 41 49 53 56|17:18 19 21 29 55|18:17 21 26 39|19:17 27 29 31 46 55|20:8 29 31 40|21:17 18 29 39 47 51 54|22:5 28 48|23:33|24:10 11 42 51 54|25:9 33 36 44 50|26:18 39 55|27:19 38 46 55|28:1 5 22 47|29:5 17 19 20 21 31 40 47|30:16 38 46 56|31:8 19 20 29 46 56|32:4 6 16 41 49|33:23 25 50|34:10 36 42|35:4 8 40 48 49|36:9 25 34 42 50|37:13 45 47 51|38:27 30 46|39:18 21 26 42 54|40:5 8 20 29 35 48|41:6 16 32 53|42:10 24 34 36 39 54|44:9 25|45:13 37|46:19 27 30 31 38 56|47:1 5 13 21 28 29 37 51|48:5 22 35 40|49:4 8 16 32 35 56|50:25 33 36|51:11 21 24 37 47 54|53:16 41|54:21 24 39 42 51|55:17 19 26 27|56:8 16 30 31 46 49'''
ADJ={int(a.split(':')[0]):set(map(int,a.split(':')[1].split())) for a in A.split('|')}
def one(f):
    d=pd.read_pickle(f); st=int(d.k.iloc[0]//100000); d=d[(d.POBP<60)&(d.AGEP<65)]
    d['o']=np.where(d.POBP==st,0,np.where(d.POBP.isin(ADJ[st]),1,2)); d['ba']=d.SCHL>=21; d['hs']=d.SCHL<=17
    e=d.ESR.isin([1,2]); d['e']=e; d['wc']=e&((d.OCCP.between(3601,4655))|(d.OCCP.between(6000,9760))); d['prof']=e&d.OCCP.between(10,3550); d['mil']=(d.MIL==1)|d.ESR.isin([4,5]); d['vet']=d.MIL.isin([1,2]); d['nw']=(d.RAC1P==1)&(d.HISP==1); d['bl']=(d.RAC1P==2)&(d.HISP==1); d['his']=d.HISP>1
    R=[]
    for (k,o),x in d.groupby(['k','o']):
        W=x[w]; r=dict(k=k,o=o,n=len(x),W=W.sum(),W2=(W.astype(float)**2).sum())
        for c in('ba','hs','e','wc','prof','mil','vet','nw','bl','his'): r[c]=W[x[c]].sum()
        z=x[x.e&(x.PERNP>0)].sort_values('PERNP'); r['earn']=z.PERNP.to_numpy()[np.searchsorted(z[w].cumsum(),z[w].sum()/2)] if len(z)>5 else np.nan
        g=x.groupby('POBP')[w].sum().sort_values(ascending=False); r['top']=' '.join(f'{int(p)}:{100*v/W.sum():.0f}' for p,v in g.head(4).items()); R.append(r)
    return pd.DataFrame(R)
if __name__=='__main__':
    with ProcessPoolExecutor(5) as ex: R=pd.concat(ex.map(one,glob.glob('wc/*.pkl')))
    R.to_pickle('wcagg.pkl'); print(len(R),R.k.nunique(),R.n.sum())
    for o in(0,1,2): x=R[R.o==o]; print(o,'share %.0f'%(100*x.W.sum()/R.W.sum()),{c:round(100*x[c].sum()/x.W.sum()) for c in('ba','hs','mil')},'wc/emp %.0f prof %.0f'%(100*x.wc.sum()/x.e.sum(),100*x.prof.sum()/x.e.sum()))
