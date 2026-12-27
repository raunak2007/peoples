import re
s=open('mex.py').read(); a,b=s.split("def show(",1); exec(a); b="def show("+b
exec(b.split("mx=h==2")[0].replace("show('CHECK","0 and show('CHECK"))
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for a_,b_,c_,p_ in R: Q[int(a_+p_)][a_+b_]+=1
P={int(k):v for k,v in json.load(open('../ci/pu.json')).items()}; cty={k:c.most_common(1)[0][0] for k,c in Q.items() if c.most_common(1)[0][1]/sum(c.values())>.8}
fn={}
for k,v in cty.items():
    if P.get(k,[None])[0]: fn.setdefault(v,P[k][0])
k_=d.k.to_numpy(); c_=d.k.map(cty).fillna('').to_numpy(); s_=(k_//100000).astype(str)
GR={'Honduran':h==8,'Guatemalan':h==7,'Salvadoran':h==11,'Cuban':h==4,'Puerto Rican':h==3,'Dominican':h==5,'Filipino':A(45,4008),'Vietnamese':A(57,4014),'Korean':A(49,4003),'Pakistani':A(54,4019),'Bangladeshi':A(39,4016),'Hmong':A(46,4001)}
for g,m in GR.items():
    p0=st(m)[0]; mi=np.where(m)[0]; res=[]
    for lab,arr in(('P',k_),('C',c_),('S',s_)):
        for a,ix in pd.Series(arr[mi]).groupby(arr[mi]).indices.items():
            if len(ix)<100 or a=='': continue
            I=mi[ix]; bb=w[I].sum(); p=np.bincount(C[I],w[I],10)/bb; ne=bb*bb/(w[I]**2).sum(); e=164.5*1.35*np.sqrt(p*(1-p)/ne)
            n=(P.get(a,['?'])[0] or '?') if lab=='P' else (a+' '+fn.get(a,'?') if lab=='C' else 'state')
            res.append((lab,a,n,len(ix),100*p,e,bb))
    print('\n#####',g,'areas',Counter(r[0] for r in res))
    for q in (0,1,2,4,7,8):
        for lab in 'PCS':
            t=sorted([r for r in res if r[0]==lab],key=lambda r:-(r[4][q]-r[5][q]))[:2 if lab!='S' else 1]
            print(NM[q][:9],f'nat {p0[q]:.0f}',lab,' | '.join(f'{r[1]} {r[2][:62] if lab!="S" else ""} {r[4][q]:.0f}±{r[5][q]:.0f} n{r[3]}' for r in t))
