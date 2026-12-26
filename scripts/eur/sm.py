import sys,struct,zlib,re,subprocess,json
sh,own=sys.argv[1],sys.argv[2]
off,size=next((r[1],r[2]) for r in json.load(open('cd.json')) if r[0]==f'gadm2_shard_{sh}.csv')
o=own.encode(); P=re.compile(b'^'+o+b',(?:'+o+b'|NL|BE|FR|ES|IT|DE|AT|GB|DK|SE|CH|NO),[^\n]*\n',re.M)
U='https://drive.usercontent.google.com/download?id=1M3XTjZG_bgzGkEZ1tJgZ6qLcuPJU5Ck4&export=download&confirm=t'
p=subprocess.Popen(['curl','-sL','-m','280','-r',f'{off}-{off+size+4000}',U],stdout=subprocess.PIPE); i=p.stdout
h=i.read(30); assert h[:4]==b'PK\x03\x04',h; ln,le=struct.unpack('<HH',h[26:30]); i.read(ln+le); d=zlib.decompressobj(-15); O=open(f's_{own}.csv','wb'); t=b''; cs=set(); seen=False
while not d.eof:
    c=i.read(1<<20)
    if not c: print(sh,'EARLY'); break
    b=t+d.decompress(c); k=b.rfind(b'\n')+1; t=b[k:]; b=b[:k]
    if not b: continue
    e=b[b.rfind(b'\n',0,k-1)+1:][:2]; cs|={b[:2],e}
    if b[:2]<=o<=e or b[:2]==b'us': O.write(b''.join(P.findall(b))); seen|=o in(b[:2],e)
    if seen and b[:2]>o and b[:2].isupper(): break
p.terminate(); print(sh,sorted(cs),O.tell(),flush=True)
