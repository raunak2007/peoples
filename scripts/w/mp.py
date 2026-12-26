exec(open('nyz.py').read().split("\nif __name__=='__main__'")[0])
sp=lambda x:x[x.LANP.isin([1970,2000,2050])]
def ad(x,rt=None):
    s=sp(x); f=lambda c:(lambda k,n,t:(k/n,min(k/n,k/((rt or rate(c))*t)),n/t))(s.loc[s.LANP==2050,c].sum(),s.loc[s.LANP!=1970,c].sum(),s[c].sum()); v=np.array(f('PWGTP')); r=np.array([f(c) for c in R]); return int(s.PWGTP.sum()),v,1.645*np.sqrt(4/80*((r-v)**2).sum(0)),len(s)
print('reference',ad(ref)[1:3])
FIPS={'Queens':'36081','Kings':'36047','Richmond':'36085','Suffolk County, NY':'36103','Westchester':'36119','Philadelphia':'42101','Broward':'12011','Wake':'37183','Suffolk County, MA':'25025','Cook':'17031','Fairfield':'09001','New Haven':'09009','Nassau':'36059'}
for k,v in fs.COUNTIES.items():
    f=next(b for a,b in FIPS.items() if k.startswith(a)); T,e,m,n=ad(co(f)); g=fs.fit(v)[1]; 
    print('%-24s %6d n=%4d named %.2f±%.2f | cant %.2f -> %.2f±%.2f | nonCant Fuj %.2f | Fuj %.2f -> %.2f'%(k,T,n,e[2],m[2],e[0],e[1],m[1],g[1],g[1]*(1-e[0]),g[1]*(1-e[1])))
print('MANHATTAN'); J={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open('nyp.json'))['features']}
def show(n,x): T,e,m,k=ad(x); b=x[x.POBP.isin([207,209,240])]; w=b.PWGTP.sum(); print('%-60s %6d n=%4d named %.2f±%.2f cant %.2f±%.2f -> %.2f±%.2f PRC/HK/TW %s minnan %d'%(n[:60],T,k,e[2],m[2],e[0],m[0],e[1],m[1],[round(100*b[b.POBP==q].PWGTP.sum()/w) for q in(207,209,240)],x[x.LANP==2030].PWGTP.sum()))
for p in sorted(J):
    if p//100==41: show(J[p],pu(p))
ma=[p for p in J if p//100==41]; show('Manhattan',co('36061'))
print('PHILA'); H={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open('php.json'))['features']}
for p in sorted(H): show(H[p],d[d.P==4200000+p])
for n,f in(('Phila','42101'),('Montgomery PA','42091'),('Bucks','42017'),('Delaware PA','42045'),('Chester','42029')): show(n,co(f))
for rt in(.35,.40,.45,.5): print('rate',rt,'Phila %.2f Manhattan %.2f Staten %.2f'%tuple(ad(co(f),rt)[1][1] for f in('42101','36061','36085')))
