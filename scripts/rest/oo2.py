src=open('oo.py').read(); exec(src[:src.index("print('ALL US-born")])
# concentration of oos Chinese within NYC + job mix, + age-controlled BA gap; central-city vs suburb
H=pd.read_pickle('oos/ny.pkl')
print('AGE-CONTROLLED 25-44 & job mix (employed)')
bins={'mgmt/biz/fin':(10,960),'tech/eng':(1005,1980),'legal':(2100,2180),'health':(3000,3550),'arts/media':(2600,2920),'edu':(2205,2555)}
y=u[u.AGEP<45]
for g in list(C)[:8]:
    x=y[y.g==g]; e=x[x.emp]; f=lambda z:' '.join(f'{k} {100*z[w][z.OCCP.between(*b)].sum()/z[w].sum():.0f}' for k,b in bins.items())
    print(g,row(x)[1]); print('   oos',f(e[e.oos])); print('   loc',f(e[~e.oos]))
print('MOVERS+: metro lift = group oos minus everyone')
z=u[(u.m=='NYC')]; 
for g in ('Chinese','Korean','Indian','Filipino','Vietnamese','Taiwanese'):
    q=z[(z.g==g)&z.oos]; print(g,'NYC oos in Manhattan',round(100*q[w][q.c=='36061'].sum()/q[w].sum()),'loc in Manh',round(100*z[w][(z.g==g)&~z.oos&(z.c=='36061')].sum()/z[w][(z.g==g)&~z.oos].sum()),len(q), 'top origin',(q.groupby('POBP')[w].sum().sort_values(ascending=False)/q[w].sum()*100).round().head(4).to_dict())
