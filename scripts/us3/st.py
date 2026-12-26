import sys,struct,zlib,subprocess,json
s=sys.argv[1]
p=subprocess.Popen(['curl','-s','-m','560',f'https://www2.census.gov/programs-surveys/acs/data/pums/2023/5-Year/csv_p{s}.zip'],stdout=subprocess.PIPE);i=p.stdout
buf=b'';out=[];H=None;n=0
while True:
    h=i.read(30-len(buf)); h=buf+h
    if h[:4]!=b'PK\x03\x04': break
    ln,le=struct.unpack('<HH',h[26:30]); nm=i.read(ln); i.read(le); d=zlib.decompressobj(-15); t=b''; csvf=nm.endswith(b'.csv'); rest=b''
    while not d.eof:
        c=i.read(1<<20)
        if not c: print(s,'EARLY',n); break
        x=d.decompress(c)
        if not csvf: continue
        L=(t+x).split(b'\n'); t=L.pop()
        for l in L:
            if H is None:
                H=l.decode().strip().replace('"','').split(','); I=[H.index(k) for k in('PUMA','POBP','LANP','PWGTP','AGEP','YOEP')]; pb=I[1]; continue
            n+=1
            if b'231' in l or b'202' in l:
                r=l.split(b',')
                if r[pb].strip(b'"').lstrip(b'0') in(b'231',b'202'): out.append([r[k].strip(b'"').decode() for k in I])
    if csvf: break
    # skip data descriptor: reposition by scanning leftover
    r=d.unused_data; k=r.find(b'PK\x03\x04')
    if k<0: r+=i.read(1<<16); k=r.find(b'PK\x03\x04')
    class R:
        def __init__(s,b,f): s.b,s.f=b,f
        def read(s,n):
            o,s.b=s.b[:n],s.b[n:]
            return o+(s.f.read(n-len(o)) if len(o)<n else b'')
    i=R(r[k:],i); buf=b''
p.terminate(); json.dump(out,open(f'm_{s}.json','w')); print(s,nm,n,len(out),sum(int(r[3]) for r in out if r[1].lstrip('0')=='231'),flush=True)
