import struct,json
t=open('tail.bin','rb').read(); i=t.find(b'PK\1\2'); o=[]
while t[i:i+4]==b'PK\1\2':
    cs,us,n,e,c=struct.unpack('<IIHHH',t[i+20:i+34]); off=struct.unpack('<I',t[i+42:i+46])[0]; nm=t[i+46:i+46+n].decode(); x=t[i+46+n:i+46+n+e]; j=0
    while j<len(x):
        h,l=struct.unpack('<HH',x[j:j+4])
        if h==1:
            v=list(struct.unpack('<%dQ'%(l//8),x[j+4:j+4+l//8*8]))
            if us==2**32-1: us=v.pop(0)
            if cs==2**32-1: cs=v.pop(0)
            if off==2**32-1: off=v.pop(0)
        j+=4+l
    o.append((nm,off,cs,us)); i+=46+n+e+c
for r in o: print(*r)
json.dump(o,open('cd.json','w'))
