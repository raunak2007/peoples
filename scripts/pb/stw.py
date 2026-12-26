import sys,struct,zlib,re,json,subprocess,os
url,off,size,out,uc,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5].encode(),sys.argv[6]
if mode=='gadmIN': fr=b'US|CA|GB|AU|IN|AE|SA|QA|KW|OM|BH|JO|LB|IQ|MY|SG|MV|IT|DE'; ur=rb'IND\.36\.[^,\n]*'
elif mode=='gbIN': fr=b'GB|IN'; ur=b'|'.join(k.encode() for k,v in json.load(open('gbst.json')).items() if v[1] in('Gujarat','Andhra Pradesh','Telangana'))
elif mode=='gadmPK': fr=b'CA|NZ|PK|IN|GB|US|AU|AE|SA|NO|DK'; ur=b'[^,\n]*'
else: fr=b'US|GB|AU|PK'; ur=b'[^,\n]*'
pat=re.compile(b'^'+uc+b',(?:'+fr+b'),(?:'+ur+b'),[^\n]*\n',re.M)
p=subprocess.Popen(['curl','-sL','-m','110','-r',f'{off}-{off+size+4000}',url],stdout=subprocess.PIPE); i=p.stdout
h=i.read(30); assert h[:4]==b'PK\x03\x04',h[:20]; ln,le=struct.unpack('<HH',h[26:30]); i.read(ln+le); d=zlib.decompressobj(-15); o=open(out,'wb'); tail=b''; n=0; seen=done=False
while not d.eof:
    c=i.read(1<<20)
    if not c: print(out,'ENDED EARLY'); break
    b=tail+d.decompress(c); k=b.rfind(b'\n')+1; tail=b[k:]; b=b[:k]; n+=len(b)
    if b[:3]==uc+b',' or b'\n'+uc+b',' in b: seen=True; o.write(b''.join(pat.findall(b)))
    elif seen: done=True; break
p.terminate(); print(out,'raw',n,'eof',d.eof,'block finished',done,os.path.getsize(out) if o.close() is None else '')
