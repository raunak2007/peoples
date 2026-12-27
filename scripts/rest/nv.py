src=open('oo.py').read(); exec(src[:src.index("print('ALL US-born")])
exec([l for l in open('pro.py').read().split('\n') if l.startswith('ab=')][0])
F=d[(d.g=='Filipino')&(d.AGEP>=25)].copy(); F['nm']=F.k.map(lambda k:nm.get(k,'')); V=F[F.STATE==32]
def occ(x):
    e=x[x.emp]; B={'health prof':(3000,3550),'health support':(3600,3655),'mgmt/biz/fin':(10,960),'tech/eng':(1005,1980),'food':(4000,4160),'cleaning':(4200,4255),'personal/gaming':(4330,4655),'sales':(4700,4965),'office':(5000,5940),'constr/repair':(6200,7640),'prod/transport':(7700,9760),'protective':(3700,3960)}
    return ' '.join(f'{k} {100*e[w][e.OCCP.between(*b)].sum()/e[w].sum():.0f}' for k,b in B.items())
def med(x):
    e=x[x.emp&(x.PERNP>0)].sort_values('PERNP'); return int(e.PERNP.to_numpy()[np.searchsorted(e[w].cumsum().to_numpy(),e[w].sum()/2)]) if len(e)>20 else 0
def st(x):
    e=x[x.emp]; b=pr(x,x.ba); p=pr(e,e.prof); wc=pr(e,e.OCCP.between(3601,4655)|e.OCCP.between(6000,9760)); g=pr(e,e.OCCP.isin([4400,4420,4435])); return f'BA {b[0]:.0f}±{b[1]:.0f} prof {p[0]:.0f}±{p[1]:.0f} wc {wc[0]:.0f}±{wc[1]:.0f} earn {med(x)} age {np.average(x.AGEP,weights=x[w]):.0f} n{len(x)} {x[w].sum()/1e3:.1f}k'
bs=lambda x,n=7:' '.join(f'{ab.get(int(p),int(p))}{100*v/x[w].sum():.0f}' for p,v in x.groupby('POBP')[w].sum().sort_values(ascending=False).head(n).items())
ub=V.POBP<60; fb=V.CIT>=4
print('NV adults 25+',len(V),round(V[w].sum()/1e3),'k; US-born',pr(V,ub),'imm',pr(V,fb))
S={'imm':V[fb],'USborn':V[ub],'born NV':V[V.POBP==32],'born CA':V[V.POBP==6],'born HI':V[V.POBP==15],'born other state':V[ub&~V.POBP.isin([32,6,15])]}
for k,x in S.items(): print(k,st(x),'|',occ(x))
print('birth states US-born NV',bs(V[ub],10)); 
fo=F[(F.STATE!=32)]; print('Fil elsewhere: born CA in CA',st(F[(F.STATE==6)&(F.POBP==6)])); print('born HI in HI',st(F[(F.STATE==15)&(F.POBP==15)])); print('imm US',st(F[F.CIT>=4]),'| US-born US',st(F[F.POBP<60])); print('imm CA',st(F[(F.CIT>=4)&(F.STATE==6)]))
print('\nAGE 25-44'); 
for k,x in S.items(): print(k,st(x[x.AGEP<45]))
print('\nmoved from other state last yr'); m=V[V.MIGSP.between(1,56)&(V.MIGSP!=32)]
for n,x in(('US-b',m[m.POBP<60]),('imm',m[m.CIT>=4])): print(n,len(x),round(x[w].sum()),' '.join(f'{ab[int(p)]}{100*v/x[w].sum():.0f}' for p,v in x.groupby('MIGSP')[w].sum().sort_values(ascending=False).head(5).items()))
print('\nAREAS'); L=[]
tot=pd.read_pickle('nop/nv.t')
for k,x in V.groupby('k'):
    q=x[x.POBP<60]; o=q[q.POBP!=32]; L.append((x[w].sum(),k,x,q,o))
for _,k,x,q,o in sorted(L,key=lambda r:-r[0]):
    print(nm[k][:88],f'adults {x[w].sum()/1e3:.1f}k {100*x[w].sum()/tot[k]:.1f}%pop imm {pr(x,x.CIT>=4)[0]:.0f} | all: {st(x)} | oos US-b n{len(o)}', (st(o)+' '+bs(o,4)) if len(o)>=40 else '')
a=pd.read_pickle('asn/nv.pkl'); a=a[((a.RAC2P19==45)|(a.RAC2P24==4008))]; f=a[a.CIT>=4].sort_values('YOEP'); print('\npop single-race all ages',a[w].sum(),'imm med',int(f.YOEP.to_numpy()[np.searchsorted(f[w].cumsum().to_numpy(),f[w].sum()/2)]))
