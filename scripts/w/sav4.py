exec(open('ska.py').read().split("\nif __name__")[0])
for f,st,m in (('39049',3900000,'map39.json'),('42091',4200000,'map42.json'),('29189',2900000,'map29.json'),('41051',4100000,'map41.json'),('27053',2700000,'map27.json'),('39035',3900000,'map39.json'),('12086',1200000,'map12.json'),('06111',600000,'map06.json')):
    N={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open(m))['features']}; c=co(f); T,e,mm,k=ad(c); print('=====',f,T,k,'named %.2f cant %.2f±%.2f'%(e[2],e[0],mm[0]),b(c))
    for p in sorted(set(c.P)):
        x=c[c.P==p]
        if len(sp(x))<15: continue
        T,e,mm,k=ad(x); print(int(p)-st,N.get(int(p)-st,'?')[:85],T,k,'named %.2f cant %.2f±%.2f'%(e[2],e[0],mm[0]),b(x))
