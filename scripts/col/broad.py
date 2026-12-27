from col import *
nr=pd.read_pickle('near.pkl'); G=['Chinese','Indian','Korean','Viet','Filip']; POB={'Chinese':[207,209],'Taiw':[240],'Indian':[210],'Korean':[217],'Viet':[247]}
I=U[(U.CIT==5)&(U.YOEP>=2015)].copy(); I['A']=I.RACASN==1; print('natl intl n',len(I),'asian %.3f'%(I[w][I.A].sum()/I[w].sum()),{g:round(I[w][I.POBP.isin(v)].sum()/I[w].sum(),3) for g,v in POB.items()})
D=U[U.CIT<5]; nh=D[D.HISP==1]; m2=nh[nh.RAC1P==9]; 
def sh(x,m): return x[w][m].sum()/x[w].sum() if len(x) else np.nan
print('natl: part-asian among NH multi',round(sh(m2,m2.RACASN==1),3)); h=D[D.HISP>1]; print('hisp part asian',round(sh(h,h.RACASN==1),3))
Z={'CMU':(4201701,3),'JHU':('Johns Hopkins University',3),'Stony Brook':(3603304,2),'Rice':(4804603,3),'Harvard/MIT':(2500611,3),'Cornell':(3602300,3),'Yale':('Yale University',3),'UIUC':(1701901,2),'USC':(603746,3),'Princeton':('Princeton University',3),'UVA':(5154001,2),'Michigan':(2602702,2),'Brown':('Brown University',3),'Stanford':(608515,3),'Columbia':(3604109,3),'UNC':(3701400,2),'Duke':(3701301,3),'Emory':('Emory University',3),'Berkeley':(600101,2),'SJSU':(608519,2),'GT':(1301406,2),'UCSD':(607312,2),'UCR':(606520,2),'UCLA':(603776,2),'Penn':(4203229,3),'UCD':(611301,2),'NYU':(3604121,3),'UT':(4805306,2),'UW':(5323317,2),'Northwestern':(1703107,3),'Houston':('University of Houston',2),'UMD':(2401101,2),'Binghamton':(3602201,2),'Buffalo':(3601202,2),'Pitt':(4201701,2),'Case':('Case Western Reserve University',3),'Caltech':('California Institute of Technology',3),'NEU/BU':(2500801,3)}
n0=I[w].sum(); nat={'A':sh(I,I.A),**{g:sh(I,I.POBP.isin(v)) for g,v in POB.items()}}; natm=sh(m2,m2.RACASN==1); K=25
out={}
for s,(k,c) in Z.items():
    if isinstance(k,str): k=nr[nr.INSTNM==k].k.iloc[0]
    x=I[(I.k==k)&(I.SCH==c)]; y=m2[(m2.k==k)&(m2.SCH==c)]; n=len(x); f=lambda v,p:(n*v+K*p)/(n+K) if n else p
    r={'A':f(sh(x,x.A),nat['A']),**{g:f(sh(x,x.POBP.isin(v)),nat[g]) for g,v in POB.items()}}; mm=(len(y)*sh(y,y.RACASN==1)+K*natm)/(len(y)+K) if len(y) else natm
    out[s]=(r,mm); print(f"{s:13s} intl n{n:4d} raw {sh(x,x.A):.2f} shr {r['A']:.2f} Ch {r['Chinese']:.2f} In {r['Indian']:.2f} Ko {r['Korean']:.2f} Vi {r['Viet']:.2f} | multi n{len(y)} part-asian raw {sh(y,y.RACASN==1) if len(y) else np.nan:.2f} shr {mm:.2f}")
pd.to_pickle(out,'broad.pkl')
