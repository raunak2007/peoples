exec(open('ska.py').read().split("\nif __name__")[0])
for f,st,m in (('06065',600000,'map06.json'),('17043',1700000,'map17.json'),('17097',1700000,'map17.json'),('26125',2600000,'map26.json'),('26161',2600000,'map26.json'),('48453',4800000,'map48.json'),('53061',5300000,'map53.json')):
    N={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open(m))['features']}; c=co(f); T,e,mm,k=ad(c); print('=====',f,T,k,'named %.2f cant %.2f±%.2f'%(e[2],e[0],mm[0]),b(c))
    for p in sorted(set(c.P)):
        x=c[c.P==p]
        if len(sp(x))<15: continue
        T,e,mm,k=ad(x); print(int(p)-st,N.get(int(p)-st,'?')[:85],T,k,'named %.2f cant %.2f±%.2f'%(e[2],e[0],mm[0]),b(x))
