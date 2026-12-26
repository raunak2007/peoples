import sys,struct,zlib,re,subprocess,json
sh,own=sys.argv[1],sys.argv[2].split(','); full=[c for c in own if c!='BR']
off,size=next((r[1],r[2]) for r in json.load(open('cd.json')) if r[0]==f'gadm2_shard_{sh}.csv')
keep={k.encode() for k in json.load(open('uskeep.json'))}
P=re.compile(b'^(?:'+b'|'.join(c.encode()+b',(?:US|'+c.encode()+b')' if c in full else c.encode()+b',US' for c in own)+b'),[^\n]*\n',re.M)
U='https://drive.usercontent.google.com/download?id=1M3XTjZG_bgzGkEZ1tJgZ6qLcuPJU5Ck4&export=download&confirm=t'
p=subprocess.Popen(['curl','-sL','-m','580','-r',f'{off}-{off+size+4000}',U],stdout=subprocess.PIPE); i=p.stdout
h=i.read(30); assert h[:4]==b'PK\x03\x04',h; ln,le=struct.unpack('<HH',h[26:30]); i.read(ln+le); d=zlib.decompressobj(-15); O={c:open(f's_{c}.csv','wb') for c in own}; t=b''; n=0; last=max(own).encode(); cs=set()
while not d.eof:
    c=i.read(1<<20)
    if not c: print(sh,'EARLY'); break
    b=t+d.decompress(c); k=b.rfind(b'\n')+1; t=b[k:]; b=b[:k]; n+=len(b); u=b[:2]; e=b[b.rfind(b'\n',0,k-1)+1:][:2]; cs|={u,e}
    if any(u<=c.encode()<=e for c in own) or u==b'us':
        for m in P.findall(b):
            f=m.split(b',')
            if f[1]!=b'US' or f[3] in keep: O[f[0].decode()].write(m)
    if u>last and u.isupper() and n>1e7: break
p.terminate(); print(sh,n,sorted(cs),{c:O[c].tell() for c in own},flush=True)
