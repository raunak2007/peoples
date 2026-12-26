exec(open('base.py').read())
N={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open('scp.json'))['features']}
rr={x['GEO_ID'][-11:]:x for x in csv.DictReader(open('../dl2/tb.txt'),delimiter='|')}
tp={t['STATEFP']+t['COUNTYFP']+t['TRACTCE']:int(t['PUMA5CE']) for t in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig'))}
def born(ps):
    e=lambda i:sum(int(rr[z][f'B05006_E{i:03d}'] or 0) for z in rr if tp.get(z) in ps); T=max(e(49),1); return T,'PRC %d HK %d TW %d'%tuple(round(100*e(i)/T) for i in(50,51,52))
def line(n,ps): x=pu(*ps); print(n[:75].ljust(75),x[x.LANP.isin([1970,2000,2050])].PWGTP.sum(),'%.3f±%.3f n=%d'%cant(x),*born(ps))
if __name__=='__main__':
    for p in sorted(N): line(f'{p} '+N[p].split('--')[-1].replace(' PUMA',''),(p,))
    for c in('81','85'): line('county 0'+c,tuple(p for p in N if str(p).startswith(c)))
    for c in Y:
        t=sum(Y[c].get(s,0) for s in S)
        if t>=20 and c in 'DALY CITY,PACIFICA,SOUTH SAN FRANCISCO,SAN BRUNO,MILLBRAE,BURLINGAME,HILLSBOROUGH,SAN MATEO,FOSTER CITY,REDWOOD CITY,SAN CARLOS,BELMONT,MENLO PARK,ATHERTON,PALO ALTO,LOS ALTOS,LOS ALTOS HILLS,MOUNTAIN VIEW,SUNNYVALE,CUPERTINO,SARATOGA,LOS GATOS,SANTA CLARA,SAN JOSE,MILPITAS,CAMPBELL,MORGAN HILL,GILROY'.split(','): print(c,t,end='; ')
