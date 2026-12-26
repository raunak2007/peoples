src=open('six6.py').read().split("\nP1,P2,N8")[0]; exec(src)
N9=J('npi9.json')
def show(x,y): c,m,q=cant(x); y=y[:8]; print('   8-name',q,'C %.3f±%.3f F %.3f'%(c,m,fs.foochow_share(y,round(c,3))),fs.fit(y)[1].round(3),y)
def full(nm,f,K):
    D=J(f'p3_{K}.json'); O=D['O']; x=co(f); r(nm,x,v(O,list(O))); r(' all owners',x,v(D['A'],list(D['A']))); show(x,v(O,list(O))); return O
def npi(f,p): r(' NPI',co(f),v(N9,[z for z in N9 if z[:3] in p]),False)
Z=lambda s:s.split()
if k=='FRA':
    f='39049'; O=full('FRANKLIN OH',f,k); npi(f,('432',)); a=Z('43016 43017 43220 43221 43026 43212 43228'); q=(3404,3405)
    r('Dublin,UA,Hilliard',pp(39,f,*q),v(O,a)); r('Rest',ex(39,f,*q),v(O,[z for z in O if z not in a]))
if k=='MON':
    f='42091'; O=full('MONTGOMERY PA',f,k); print({z:sum(c.values()) for z,c in sorted(O.items(),key=lambda t:-sum(t[1].values()))[:16]})
    a=[z for z in O if any(w in z for w in('Lower Merion','Upper Merion','Narberth','Conshohocken','Whitemarsh','Plymouth','Bridgeport'))]; r('Lower Merion,KoP',pp(42,f,3116),v(O,a)); r('Rest',ex(42,f,3116),v(O,[z for z in O if z not in a]))
if k=='STL':
    f='29189'; O=full('ST LOUIS CO',f,k); npi(f,('631','630')); a=Z('63017 63005 63011 63021 63141 63131 63040 63038 63122 63124 63105 63130 63132 63117 63144 63119'); q=(1904,1905)
    r('West+inner central',pp(29,f,*q),v(O,a)); r('Rest',ex(29,f,*q),v(O,[z for z in O if z not in a]))
if k=='POR':
    f='41051'; O=full('MULTNOMAH',f,k); npi(f,('972',)); a=Z('97201 97204 97205 97209 97210 97219 97221 97229 97231 97239 97225 97035'); e=Z('97206 97266 97236 97216 97220 97230 97233 97030 97080 97060 97024 97213 97215')
    r('West side',pp(41,f,5114),v(O,a)); r('SE,East,Gresham',pp(41,f,5102,5103,5116),v(O,e)); r('Rest inner',pp(41,f,5101,5105),v(O,[z for z in O if z not in a+e]))
if k=='HEN':
    f='27053'; O=full('HENNEPIN',f,k); npi(f,('554','553')); a=[z for z in O if z[:4]=='5540' or z[:4]=='5541' and z not in('55416','55410x')]; q=(1608,1609,1610)
    r('Minneapolis city',pp(27,f,*q),v(O,a)); r('Suburbs',ex(27,f,*q),v(O,[z for z in O if z not in a]))
if k=='CUY':
    f='39035'; O=full('CUYAHOGA',f,k); npi(f,('441',)); a=Z('44139 44122 44124 44120 44143 44022 44040 44118 44121'); q=(709,710)
    r('East suburbs',pp(39,f,*q),v(O,a)); c=Z('44114 44103 44104 44105 44106 44108 44110 44102 44111 44135 44109 44113 44115 44127 44128 44112 44119'); r('Cleveland city',pp(39,f,703,707,708),v(O,c)); r('W+S suburbs',pp(39,f,701,702,704,705,706),v(O,[z for z in O if z not in a+c]))
if k=='MIA':
    f='12086'; O=full('MIAMI-DADE',f,k); npi(f,('331','332','330'))
if k=='VEN':
    f='06111'; T=Z('91360 91361 91362 91320 91377 91358 91319'); s=Z('93062 93063 93064 93065 93094 93099'); D=lambda D:[z for z in D if z in T or z[:3]=='930' and z not in Z('93013 93014 93067')]
    al=sorted(set(D(DR))|set(D(N9))); b=lambda z:add(v(DR,z),v(N9,z)); r('VENTURA both',co(f),b(al),False); r('DRE',co(f),v(DR,al),False); r('NPI',co(f),v(N9,al),False); show(co(f),b(al))
    r('Thousand Oaks',pp(6,f,11102),b(T),False); r('Rest',ex(6,f,11102),b([z for z in al if z not in T]),False)
