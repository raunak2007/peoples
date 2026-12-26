import sys
src=open('fives.py').read().split("\nif k in(")[0]; exec(src)
P1,P2,N8=J('pull.json'),J('pull2.json'),J('npi8.json'); P1['TRA']=P2['TRA']
def show(n,x,y): c,m,q=cant(x); y=y[:8]; print('   8-name',n,q,'C %.3f±%.3f F %.3f'%(c,m,fs.foochow_share(y,round(c,3))),fs.fit(y)[1].round(3),y)
def own(nm,f,K):
    O=P1[K]['O']; x=co(f); r(nm,x,v(O,list(O))); r(' all owners',x,v(P1[K]['A'],list(P1[K]['A']))); show(nm,x,v(O,list(O))); return O
if k=='dup':
    O=own('DUPAGE','17043','DUP'); a=['NAPERVILLE','AURORA','LISLE','WOODRIDGE','WARRENVILLE']; r('Naperville, Lisle, Aurora',pp(17,'17043',4305,4306),v(O,a)); r('Rest DuPage',ex(17,'17043',4305,4306),v(O,[z for z in O if z not in a]))
if k=='lak': O=own('LAKE','17097','LAK'); r('Vernon,Buffalo Grove,Deerfield',pp(17,'17097',9705),v(O,['BUFFALO GROVE','VERNON HILLS','LINCOLNSHIRE','DEERFIELD','RIVERWOODS','HIGHLAND PARK']))
if k=='sno':
    O=own('SNOHOMISH','53061','SNO'); r('Bothell, Mill Creek',pp(53,'53061',26103),v(O,['BOTHELL','MILL CREEK','WOODINVILLE'])); r('Lynnwood,Edmonds,Mukilteo',pp(53,'53061',26104,26105),v(O,['LYNNWOOD','EDMONDS','MOUNTLAKE TERRACE','MUKILTEO','BRIER'])); r('Everett & north',pp(53,'53061',26101,26102,26106),v(O,['EVERETT','LAKE STEVENS','MARYSVILLE','ARLINGTON','MONROE','SNOHOMISH','GRANITE FALLS','STANWOOD']))
if k=='mi': O=own('WASHTENAW','26161','AA'); x=co('26161'); r('NPI 481',x,v(N8,[z for z in N8 if z[:3]=='481']),False); z=[z for z in N8 if z[:3] in('480','483') and z[:4] not in('4804','4806','4807','4808')and z not in('48021','48026','48035','48036','48038','48010','48312','48313','48314','48315','48316','48317','48310')]; r('OAKLAND NPI',co('26125'),v(N8,z),False); r('Troy',pp(26,'26125',2903),v(N8,z),False)
if k=='tra':
    O=own('TRAVIS','48453','TRA'); n=[z for z in O if z in('78758','78759','78750','78726','78729','78727','78757','78753','78728')]; w=[z for z in O if z in('78732','78733','78734','78735','78736','78737','78738','78739','78746','78749','78730','78731','78669','78645','78748')]
    r('Northwest+north',pp(48,'48453',5302,5305),v(O,n)); r('West+SW',pp(48,'48453',5308,5309),v(O,w)); r('Central, E, S',pp(48,'48453',5301,5303,5304,5306,5307),v(O,[z for z in O if z not in n+w])); r('NPI',co('48453'),v(N8,[z for z in N8 if z[:3]=='787']),False)
if k=='riv':
    o='91752 92860 92879 92880 92881 92882 92883 92877 92878'.split(); al=[z for z in set(DR)|set(N8) if z[:3] in('925','922') or z in o]; b=lambda z:add(v(DR,z),v(N8,z)); f='06065'
    r('RIVERSIDE both',co(f),b(al),False); r('DRE',co(f),v(DR,al),False); r('NPI',co(f),v(N8,al),False)
    n=['91752','92880','92509']; r('Eastvale, Jurupa',pp(6,f,6514),b(n),False); r('Rest',ex(6,f,6514),b([z for z in al if z not in n]),False)
