import sys,csv,glob
from collections import Counter,defaultdict
exec(open('rm.py').read().split("\nif __name__=='__main__'")[0])
d.P=d.P.astype(int); J=lambda f:json.load(open(f)); DR=J('drez.json'); NP=J('npi7.json'); FB=J('fb.json'); AZ=J('az.json')
def v(D,ks): return [sum(D.get(k,{}).get(s,0) for k in ks) for s in S]
add=lambda *a:[sum(x) for x in zip(*a)]
def pp(st,c,*q): x=co(c); return x[x.P.isin([st*100000+p for p in q])]
def ex(st,c,*q): x=co(c); return x[~x.P.isin([st*100000+p for p in q])]
k=sys.argv[1]; r=lambda n,x,y,h=True:run(n,x,y,homes=h,corr=False)
if k in('sb','cc'):
    both=lambda z:add(v(DR,z),v(NP,z))
    if k=='sb':
        A={'Chino, Chino Hills':((7119,),'91709 91710 91708'),'Rancho Cucamonga':((7111,),'91701 91730 91737 91739 91729'),'Ontario, Upland, Montclair':((7118,7112),'91761 91762 91764 91784 91786 91763 91758 91785')}
        o=[z for z in set(DR)|set(NP) if z[:3] in('923','924')and z[:4]!='9220']+['91701'][:0]; f='06071'
        A['Rest (Fontana, Redlands etc)']=(None,' '.join(o))
    else:
        A={'San Ramon, Danville':((1305,),'94582 94583 94526 94506 94507'),'Richmond, El Cerrito, Hercules':((1301,1310),'94530 94801 94803 94804 94805 94806 94820 94547 94564 94572 94525 94569'),'Walnut Creek, Lafayette, Concord':((1311,1312,1313),'94595 94596 94597 94598 94549 94556 94563 94518 94519 94520 94521 94523 94553 94517'),'Antioch, Brentwood, Pittsburg':((1308,1309,1314),'94509 94531 94513 94561 94565 94511')}; f='06013'
    al=' '.join(z for _,z in A.values()).split(); us=[p for p,_ in A.values() if p]; us=[q for p in us for q in p]
    r('COUNTY both',co(f),both(al),False); r('COUNTY DRE',co(f),v(DR,al),False); r('COUNTY NPI',co(f),v(NP,al),False)
    for n,(p,z) in A.items(): r(n,pp(6,f,*p) if p else ex(6,f,*us),both(z.split()),False)
elif k=='fb':
    O=FB['O']; A={'Sugar Land, Stafford':((4902,),'77478 77479 77498 77477'),'Missouri City, south':((4901,4907),'77459 77489 77545 77583 77053 77578'),'Katy side, Cinco Ranch, Fulshear':((4904,4906),'77494 77450 77493 77441 77407 77423'),'Richmond, Rosenberg':((4903,),'77406 77469 77471')}
    al=' '.join(z for _,z in A.values()).split(); r('FORT BEND owner-occ',co('48157'),v(O,al)); r('all owners',co('48157'),v(FB['A'],list(FB['A'])))
    for n,(p,z) in A.items(): r(n,pp(48,'48157',*p),v(O,z.split()))
elif k=='az':
    O=AZ['O']; c='04013'; r('MARICOPA owner-occ',co(c),v(O,list(O))); r('all owners',co(c),v(AZ['A'],list(AZ['A'])))
    A={'Chandler, Gilbert, Sun Lakes':((105,106,107,135),['CHANDLER','GILBERT','SUN LAKES','QUEEN CREEK']),'Tempe, Mesa':((101,102,103,104,108,109),['TEMPE','MESA'])}
    us=[q for p,_ in A.values() for q in p]
    for n,(p,z) in A.items(): r(n,pp(4,c,*p),v(O,z))
    r('Phoenix, Scottsdale, west',ex(4,c,*us),v(O,[z for z in O if z not in sum([z for _,z in A.values()],[])]))
else:
    RE,CS=defaultdict(Counter),defaultdict(Counter); OT=set('CHAN WONG LEE LAM LEUNG CHEUNG HO NG YU WU YANG MA CHENG CHOW KIM NGUYEN'.split())
    for f in glob.glob('../va/*.txt'):
        seen=set()
        for x in csv.DictReader(open(f,encoding='latin-1'),delimiter='\t',quoting=csv.QUOTE_NONE):
            t=(x['INDIVIDUAL NAME'] or '').upper().split(); z=(x['FIVE DIGIT ZIP CODE'] or '')[:5]
            if len(t)<2 or t[-1] not in S or (t[0],t[-1],z) in seen: continue
            seen.add((t[0],t[-1],z)); (CS if '1201' in f else RE)[z][t[-1]]+=1
    fx=lambda D:[z for z in D if z[:3] in('220','221') and z not in('22025','22026','22172','22191','22192','22193','22134','22135') or z in('20120','20121','20124','20151','20170','20171','20190','20191','20194')]
    f='51059'; al=sorted(set(fx(RE))|set(fx(NP))|set(fx(CS))); b=lambda z:add(v(RE,z),v(NP,z))
    r('FAIRFAX RE+NPI',co(f),b(al),False); r('RE',co(f),v(RE,al),False); r('NPI',co(f),v(NP,al),False); r('cosmetologists',co(f),v(CS,al),False)
    N=[z for z in al if z in '22101 22102 22066 22043 22046 22180 22181 22182 22124 22027 22030 22031'.split()]
    r('McLean, Vienna, Oakton',pp(51,f,61001,5904),b([z for z in al if z in '22101 22102 22066 22043 22046 22180 22181 22182 22124 22027'.split()]),False)
    r('Herndon,Reston,Chantilly,Centreville',pp(51,f,5901,5902,5905),b([z for z in al if z[:2]=='20'or z=='22033'or z=='22079']),False)
