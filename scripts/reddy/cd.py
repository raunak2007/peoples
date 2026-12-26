import urllib.request,struct,json
from concurrent.futures import ThreadPoolExecutor as T
B='https://cg-519a459a-0ea3-42c2-b7bc-fa1143481f74.s3-us-gov-west-1.amazonaws.com/bulk-downloads/%d/indiv%02d.zip'
def go(y):
    u=B%(y,y%100); r=lambda a:urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes='+a}),timeout=40).read()
    t=r('-200000'); out=[]; i=t.find(b'PK\1\2')
    while i>=0 and t[i:i+4]==b'PK\1\2':
        cs,us,n,e,c=struct.unpack('<IIHHH',t[i+20:i+34]); off=struct.unpack('<I',t[i+42:i+46])[0]; nm=t[i+46:i+46+n].decode(); x=t[i+46+n:i+46+n+e]
        j=0
        while j<len(x):
            h,l=struct.unpack('<HH',x[j:j+4]); 
            if h==1:
                v=list(struct.unpack('<%dQ'%(l//8),x[j+4:j+4+l//8*8]))
                if us==2**32-1: us=v.pop(0)
                if cs==2**32-1: cs=v.pop(0)
                if off==2**32-1: off=v.pop(0)
            j+=4+l
        out.append((y,nm,off,cs,us)); i+=46+n+e+c
    return out
M=sum(T(5).map(go,[2018,2020,2022,2024,2026]),[])
json.dump(M,open('m.json','w'))
for m in M: print(m[0],m[1],m[3]//10**6)
