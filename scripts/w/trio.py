import sys
from collections import Counter
exec(open('rm.py').read().split("\nif __name__=='__main__'")[0])
d.P=d.P.astype(int); J=lambda f:json.load(open(f)); X=J('lvhn.json'); N6=J('npi6.json'); DR=J('drez.json'); SB=J('sacb.json')
v=lambda D,ks=None:[sum(D.get(k,{}).get(s,0) for k in (ks if ks is not None else D)) for s in S]
pp=lambda st,*q:d[d.P.isin([st*100000+x for x in q])]
if sys.argv[1]=='lv':
    c=co('32003'); O=X['O']; run('LV owner-occ',c,v(O),corr=False); run('LV all owners',c,v(X['A']),corr=False); run('LV NPI',c,N6['LV'],homes=False,corr=False)
    run('Spring Valley',pp(32,410,411),v(O,['SPRING VALLEY']),corr=False); run('Henderson',pp(32,413,414,415),v(O,['HENDERSON']),corr=False)
    run('Las Vegas city W/NW Summerlin',pp(32,404,405,406,407),v(O,['LAS VEGAS']),corr=False); run('Enterprise, Paradise',pp(32,409,412),v(O,['ENTERPRISE','PARADISE']),corr=False)
elif sys.argv[1]=='hn':
    c=co('15003'); O=X['HO']; run('Honolulu HI mail',c,v(O),corr=False); run('all owners',c,v(X['HA']),corr=False); run('NPI',c,N6['HNL'],homes=False,corr=False)
    z=lambda p:[k for k in O if k[0] in p]
    run('Nuuanu-Kalihi, Downtown',pp(15,305),v(O,z('1')),corr=False); run('Waikiki, Makiki, Manoa',pp(15,304),v(O,z('2')),corr=False); run('East Honolulu',pp(15,303),v(O,z('3')),corr=False); run('Rest of Oahu',pp(15,301,302,306,307,308),v(O,z('456789')),corr=False)
else:
    c=co('06067'); b=v(SB); dr=v(DR,[z for z in DR if z[:3] in('958','956','957') and z not in('95616','95618','95747','95661','95678','95765','95677','95648','95746','95776','95691','95695','95762','95687','95620','95617')])
    run('Sac NPI',c,N6['Sac'],homes=False,corr=False); run('Sac biz owners',c,b,corr=False); run('Sac DRE',c,dr,homes=False,corr=False); run('Sac biz+DRE',c,[x+y for x,y in zip(b,dr)],corr=False); run('ALL',c,[x+y+w for x,y,w in zip(b,dr,N6['Sac'])],homes=False,corr=False)
