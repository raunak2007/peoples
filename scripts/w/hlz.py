import sys; sys.argv=['x','none']
exec(open('trio.py').read().split("\nif sys.argv")[0])
O=X['HO']; z=lambda p:[k for k in O if k[0] in p]; L=X['O']; OUT={}
hc,lc=co('15003'),co('32003'); w=pp(15,304); sv=pp(32,410,411)
for f,A in (('15003',{'Nuuanu, Downtown, Kalihi':(pp(15,305),v(O,z('1'))),'East Honolulu':(pp(15,303),v(O,z('3'))),'Rest of Oahu outside town':(pp(15,301,302,306,307,308),v(O,z('456789'))),'ALL but Waikiki':(hc[hc.P!=1500304],v(O,z('13456789'))),'Waikiki, Makiki, Manoa':(w,v(O,z('2'))),'County':(hc,v(O))}),
 ('32003',{'Spring Valley':(sv,v(L,['SPRING VALLEY'])),'Rest of Clark County':(lc[~lc.P.isin([3200410,3200411])],v(L,[k for k in L if k!='SPRING VALLEY']))})):
    for k,(x,y) in A.items():
        c,m,n=cant(x); y=y[:8]; F=fs.foochow_share(y,round(c,3)); print(f,k,sp(x).PWGTP.sum(),n,'C %.3f±%.3f F %.3f'%(c,m,F),fs.fit(y)[1].round(3),y); OUT[f+k]=dict(C=round(c,3),F=F,names=y)
json.dump(OUT,open('hlz.json','w'))
