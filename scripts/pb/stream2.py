import sys,struct,zlib,re,json
ids=json.load(open('gbids.json')); i=sys.stdin.buffer; h=i.read(30); ln,le=struct.unpack('<HH',h[26:30]); i.read(ln+le); d=zlib.decompressobj(-15); o=open('punjab_gb.csv','wb'); tail=b''; n=0
pat=re.compile(rb'^IN,(?:GB|NZ|IN|IT|AU),(?:'+b'|'.join(k.encode() for k in ids)+rb'),[^\n]*\n',re.M); seen=False
while not d.eof:
    c=i.read(1<<20)
    if not c: print('ENDED EARLY'); break
    b=tail+d.decompress(c); k=b.rfind(b'\n')+1; tail=b[k:]; b=b[:k]; n+=len(b)
    if b'IN,' in b[:3] or b'\nIN,' in b: seen=True; o.write(b''.join(pat.findall(b)))
    elif seen: print('past IN'); break
print('raw',n,'eof',d.eof)
