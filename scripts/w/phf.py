exec(open('mp.py').read().split("\nprint('reference'")[0])
Dz=json.load(open('phz.json')); H=None
A={'Northeast (Far, Central/Lower, N Delaware)':('Far Northeast','Central and Lower Northeast','North Delaware'),'South Philadelphia and Center City':('South and Lower South','(Central) PUMA'),'Rest':('Northwest','Upper North','(North)','West and West','Lower North and River','University')}
ZP={'Northeast (Far, Central/Lower, N Delaware)':'19111 19114 19115 19116 19124 19135 19136 19137 19149 19152 19154 19120','South Philadelphia and Center City':'19102 19103 19106 19107 19145 19146 19147 19148 19123 19130'}
HN={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open('php.json'))['features']}; seen=set()
allz=set(' '.join(ZP.values()).split())
for k,ks in A.items():
    ps=[p for p,n in HN.items() if any(q in n for q in ks) and not (k[0]=='R' and p in seen)]; seen|=set(ps)
    x=d[d.P.isin([4200000+p for p in ps])]; T,e,m,n=ad(x); zz=ZP[k].split() if k in ZP else [z for z in Dz if z not in allz]; y=[sum(Dz.get(z,{}).get(s,0) for z in zz) for s in S]; q=fs.fit(y[:8])[1]; F,G=free(y)
    print(k,len(ps),'speakers',T,'named %.2f±%.2f cant %.2f±%.2f -> %.2f±%.2f'%(e[2],m[2],e[0],m[0],e[1],m[1]),'| names',sum(y),'Zheng/Zhang %.2f nonCant Fuj %.2f (%.2f-%.2f)'%(y[0]/y[1],q[1],q[0],q[2]),'names-only Fuj %.2f Guangdong %.2f'%(F[1],G[1]),y[:8])
a=[ad(d[d.P.isin([4200000+p for p in HN if any(q in HN[p] for q in ks)])]) for ks in list(A.values())[:2]]
print('naming gap NE vs South/Center %.2f vs %.2f'%(a[0][1][2],a[1][1][2]))
print('city:',ad(co('42101'))[1:3],'F raw',fs.foochow_share(fs.COUNTIES['Philadelphia County, PA'],.459),'F corr',fs.foochow_share(fs.COUNTIES['Philadelphia County, PA'],round(ad(co('42101'))[1][1],3)))
