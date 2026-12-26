import sys,struct,zlib,re
i=sys.stdin.buffer; h=i.read(30); ln,le=struct.unpack('<HH',h[26:30]); i.read(ln+le); d=zlib.decompressobj(-15); o=open('punjab.csv','wb'); tail=b''; n=0
pat=re.compile(rb'^IN,(?:US|CA|GB|AU|NZ|IT|DE|FR|ES|PT|GR|BE|NL|AT|NO|SE|KE|MY|SG|PH|AE|HK|TH|IN|AR|DK|FI|CY),IND\.28\.[^\n]*\n',re.M)
while not d.eof:
    c=i.read(1<<20)
    if not c: print('ENDED EARLY'); break
    b=tail+d.decompress(c); k=b.rfind(b'\n')+1; tail=b[k:]; b=b[:k]; n+=len(b)
    if b'IND.28.' in b: o.write(b''.join(pat.findall(b)))
print('raw',n,'eof',d.eof)
