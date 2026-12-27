import re
s=open('mex.py').read().split("def show(")[0]; exec(s)
B=pd.concat([pd.read_pickle(f) for f in glob.glob('blk/*.pkl')],ignore_index=True)
allC,allw,alld=C,w,d
def cats(d):
    o,i=d.OCCP.to_numpy(),d.INDP.to_numpy()
    tech=((o>=1005)&(o<=1108))|(o==110)|(o==1400); aide=(o>=3600)&(o<=3655); med=((o>=3000)&(o<=3550))|(o==350)
    return np.select([o==9130,tech,aide,med,(i>=9370)&(i<=9590)|(i==9670),(i>=7860)&(i<=7890),i==770,i==8680,(i>=1070)&(i<=3990),np.isin(i,[7690,7770,9290]),np.isin(i,[6390,6380])],[0,1,2,3,4,5,6,7,8,9,10],11)
NM=['truck','tech','aides','med prof','pub admin','educ','constr','restaur','factory','clean','wareh','other']
def st(C,w,m):
    ix=np.where(m)[0]; b=w[ix].sum(); p=np.bincount(C[ix],w[ix],12)/b; ne=b*b/(w[ix]**2).sum(); return 100*p,164.5*1.35*np.sqrt(p*(1-p)/ne),len(ix),b
def show(n,C,w,m):
    p,e,k,b=st(C,w,m); print(n[:50].ljust(50),' '.join(f'{a[:4]}{x:5.1f}±{y:<3.1f}' for a,x,y in zip(NM,p,e)),k,round(b))
show('ALL',cats(alld),allw,np.ones(len(alld),bool))
C=cats(B); w=B.PWGTP.to_numpy(float); a1,a2=B.ANC1P.to_numpy(),B.ANC2P.to_numpy(); pob=B.POBP.to_numpy()
car=lambda a:(a>=300)&(a<=336); afr=lambda a:(a>=400)&(a<599)
nh=B.HISP.to_numpy()==1; us=pob<60; im=car(a1)|car(a2)|afr(a1)|afr(a2); gen=(a1==599)|(a2==599)
A=nh&us&~im
print('Black alone',w.sum(),'ADOS proxy',w[A].sum()/w.sum(),'generic African in it',w[A&gen].sum()/w[A].sum(),'not reported',w[A&np.isin(a1,[999,-9])].sum()/w[A].sum())
print('anc1 top',pd.Series(w[A]).groupby(a1[A]).sum().sort_values(ascending=False).head(8).to_dict())
show('ADOS',C,w,A); show('ADOS excl generic African',C,w,A&~gen); sx=B.SEX.to_numpy(); show(' men',C,w,A&(sx==1)); show(' women',C,w,A&(sx==2))
show('US-born Caribbean anc',C,w,nh&us&(car(a1)|car(a2))); show('US-born African anc',C,w,nh&us&(afr(a1)|afr(a2)))
show('African-born',C,w,nh&(pob>=400)&(pob<=469)); show('Caribbean-born',C,w,nh&(pob>=300)&(pob<=399)&(pob!=303)&~((pob>=310)&(pob<=316)))
cw=B.COW.to_numpy(); print('government job: ADOS',w[A&np.isin(cw,[3,4,5])].sum()/w[A].sum())
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for x,y,z,p in R: Q[int(x+p)][x+y]+=1
P={int(k):v for k,v in json.load(open('../ci/pu.json')).items()}; cty={k:c.most_common(1)[0][0] for k,c in Q.items() if c.most_common(1)[0][1]/sum(c.values())>.8}
fn={}
for k,v in cty.items():
    if P.get(k,[None])[0]: fn.setdefault(v,P[k][0])
c=B.k.map(cty).fillna('').to_numpy(); k=B.k.to_numpy(); mi=np.where(A)[0]
def grp(arr,mn):
    r=[]
    for a,ix in pd.Series(arr[mi]).groupby(arr[mi]).indices.items():
        if len(ix)<mn or a=='': continue
        m=np.zeros(len(B),bool); m[mi[ix]]=1; r.append((a,)+st(C,w,m))
    return r
co=grp(c,300); print('\n## counties',len(co))
for r in sorted(co,key=lambda r:-r[4])[:42]: print((r[0]+' '+fn.get(r[0],'?'))[:50].ljust(50),' '.join(f'{a[:4]}{x:5.1f}±{y:<3.1f}' for a,x,y in zip(NM,r[1],r[2])),r[3],round(r[4]))
pu=grp(k,200); sg=grp(k//100000,300)
for q in range(11):
    f=lambda L,n:sorted(L,key=lambda r:-(r[1][q]-r[2][q]))[:n]
    print('\n#',NM[q]); print(' P',' | '.join(f"{r[0]} {(P.get(r[0],['?'])[0] or '?')[:70]} {r[1][q]:.0f}±{r[2][q]:.0f} n{r[3]}" for r in f(pu,4)))
    print(' C',' | '.join(f"{r[0]} {fn.get(r[0],'?')[:45]} {r[1][q]:.0f}±{r[2][q]:.0f} n{r[3]}" for r in f(co,4))); print(' S',' | '.join(f"{r[0]} {r[1][q]:.0f}±{r[2][q]:.0f} n{r[3]}" for r in f(sg,5)))
