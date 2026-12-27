import zipfile,io,json
from collections import Counter
NE={9,23,25,33,34,36,42,44,50}; MW={17,18,19,20,26,27,29,31,38,39,46,55}; SO={1,5,10,11,12,13,21,22,24,28,37,40,45,47,48,51,54}
reg=lambda b:'CA' if b==6 else 'NE' if b in NE else 'MW' if b in MW else 'SO' if b in SO else 'WE' if b<60 else 'ITALY' if b==120 else 'ABR'
C=Counter();N=Counter();U=0
with zipfile.ZipFile('dl/p5.zip').open('PUMS5_06.TXT') as f:
    for l in f:
        if l[:1]==b'H': pu=l[13:18]; sd=pu[:3]==b'081'
        elif sd:
            w=int(l[12:16]); a=(l[55:58],l[58:61]); b=reg(int(l[71:74])); age=int(l[24:26]); U+=w
            g=0 if age<25 else 1 if age<45 else 2 if age<65 else 3
            it=b'051' in a or b'068' in a
            C[(pu.decode(),it,b,g)]+=w; N[(pu.decode(),it,b,g)]+=1
json.dump([[*k,v,N[k]] for k,v in C.items()],open('it00.json','w')); print('2000 total',U,'italian',sum(v for k,v in C.items() if k[1]))
