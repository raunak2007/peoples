import pandas as pd,numpy as np,glob
src=open('nop.py').read(); exec(src[:src.index("d=pd.concat")]); w='PWGTP'
exec("MET="+src[src.index("MET={")+4:src.index("}",src.index("MET={"))+1])
LOC={'NYC':(36,34,9),'NYC suburbs':(36,34,9),'N/C Jersey':(34,36,42),'Boston':(25,33,44),'Philly':(42,34,10),'DC':(11,24,51),'Chicago':(17,18),'Portland':(41,53),'Minneapolis':(27,55)}
d=pd.concat([pd.read_pickle(f) for f in glob.glob('oos/*.pkl')],ignore_index=True); d['c']=d.k.map(cty)
c2m={c:n for n,cs in MET.items() for c in cs.split()}; d['m']=d.c.map(c2m).fillna('rest')
C={'Chinese':(43,4000),'Taiwanese':(44,4005),'Indian':(38,4015),'Filipino':(45,4008),'Japanese':(48,4002),'Korean':(49,4003),'Vietnamese':(57,4014),'Pakistani':(54,4019),'Bangladeshi':(39,4016),'Hmong':(46,4001),'Cambodian':(42,4007),'Laotian':(50,4010)}
d['g']=''
for g,(a,b) in C.items(): d.loc[(d.RAC2P19==a)|(d.RAC2P24==b),'g']=g
def loc(m,st): return (LOC.get(m) or ()) + (st,)
d['oos']=[p<60 and p not in loc(m,s) for p,m,s in zip(d.POBP,d.m,d.STATE)]
d['ba']=d.SCHL>=21; d['prof']=d.OCCP.between(10,3550); d['emp']=d.ESR.isin([1,2,4,5])
u=d[(d.POBP<60)&(d.AGEP>=25)].copy()
t=pd.concat([pd.read_pickle(f'{f}') for f in glob.glob('oos/*.t')]).reset_index(); t['c']=t.k.map(cty); t['m']=t.c.map(c2m).fillna('rest'); t['oos']=[p not in loc(m,k//100000) for p,m,k in zip(t.POBP,t.m,t.k)]
tt=lambda x:(100*x[w][x.oos].sum()/x[w].sum(),100*x[w][x.oos&x.ba].sum()/x[w][x.oos].sum(),100*x[w][~x.oos&x.ba].sum()/x[w][~x.oos].sum())
def pr(x,m):
    W=x[w].sum(); 
    if not W: return np.nan,0
    p=x[w][m].sum()/W; ne=W**2/(x[w]**2).sum()/1.5; return 100*p,164.5*np.sqrt(max(p*(1-p),.25/ne)/ne)
def row(x,mn=60):
    if len(x)<mn: return
    o,om=pr(x,x.oos); O=x[x.oos];I=x[~x.oos]; b=pr(O,O.ba);bi=pr(I,I.ba); eo,ei=O[O.emp],I[I.emp]; po,pi=pr(eo,eo.prof),pr(ei,ei.prof); md=lambda z:np.median(np.repeat(z.PERNP.fillna(0),(z[w]//5+1).astype(int))) if len(z)>25 else 0
    return o,f'oos {o:.0f}±{om:.0f} | BA oos {b[0]:.0f}±{b[1]:.0f} loc {bi[0]:.0f}±{bi[1]:.0f} | prof {po[0]:.0f}±{po[1]:.0f} / {pi[0]:.0f}±{pi[1]:.0f} | earn {md(eo)/1e3:.0f}/{md(ei)/1e3:.0f} | n {len(O)}/{len(I)} {x[w].sum()/1e3:.0f}k'
print('ALL US-born 25+', '%.0f BA %.0f/%.0f'%tt(t))
for g in C: print(g,row(u[u.g==g])[1])
print('\nBENCH'); B={}
for m,x in t.groupby('m'): B[m]=tt(x); print(m,'%.0f BA %.0f/%.0f'%B[m])
for g in list(C)[:8]:
    print('\n##',g); L=[]
    for m in list(MET)+['rest']:
        r=row(u[(u.g==g)&(u.m==m)],70)
        if r: L.append((r[0],m,r[1]))
    for r in sorted(L,reverse=True): print(' ',r[1],r[2],f'| all {B[r[1]][0]:.0f}')
A=u[u.g!='']
def pum(mets,g,mn,top=100):
    x=u[u.m.isin(mets)]; x=x[x.g==g] if g else x[x.g!='']; L=[]; 
    for k,y in x.groupby('k'):
        r=row(y,mn)
        if r: L.append((r[0],nm.get(k,k),r[1],tt(t[t.k==k])[0]))
    L.sort(reverse=True); print(f'\n>> {g or "All Asian"} {mets} n={len(L)}')
    for r in (L if len(L)<=top else L[:top//2]+[None]+L[-top//2:]): print('  ',*( [str(r[1])[:70],r[2],f'| all {r[3]:.0f}'] if r else ['...']))
pum(['NYC'],'Chinese',45); pum(['NYC'],None,90,20); pum(['Bay','LA/OC','San Diego'],'Chinese',90,24); pum(['Bay','LA/OC','San Diego'],None,250,20)
pum([m for m in MET if m not in('NYC','Bay','LA/OC','San Diego')],None,100,30)
pum(list(MET)+['rest'],'Indian',45,24); pum(list(MET),'Korean',45,16); pum(list(MET),'Filipino',90,16)
