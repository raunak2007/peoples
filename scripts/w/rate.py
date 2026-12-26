import sys; sys.argv=['x','none']; exec(open('fives.py').read().split("\nif k in(")[0])
for n,x in (('P hi',pp(41,'41051',5102,5103,5116)),('P lo',ex(41,'41051',5102,5103,5116)),('S lo',pp(29,'29189',1904,1905)),('S hi',ex(29,'29189',1904,1905))): c,m,q=cant(x); print(n,sp(x).PWGTP.sum(),q,'%.3f %.3f'%(c,m))
a=set('63017 63005 63011 63021 63141 63131 63040 63038 63122 63124 63105 63130 63132 63117 63144 63119'.split()); O=J('p3_STL.json')['O']
import foochow_surnames as F
for n,z,c in(('W',[t for t in O if t in a],.112),('R',[t for t in O if t not in a],.380)): y=v(O,z)[:8]; print(n,tuple(y),F.foochow_share(y,c),F.fit(y)[1].round(3))
