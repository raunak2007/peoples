import struct,sys
def rd(p,flt=None,cols=None):
    f=open(p,'rb') if isinstance(p,str) else p; h=f.read(32); n,hl,rl=struct.unpack('<IHH',h[4:12]); fd=f.read(hl-32); F=[];o=1
    for i in range(0,len(fd)-31,32):
        if fd[i]==13: break
        nm=fd[i:i+11].split(b'\0')[0].decode('latin1'); L=fd[i+16]; F.append((nm,o,L)); o+=L
    want=[x for x in F if cols is None or x[0] in cols]
    for _ in range(n):
        r=f.read(rl)
        if len(r)<rl: break
        x={a:r[b:b+c].decode('latin1').strip() for a,b,c in want}
        if flt is None or flt(x): yield x
