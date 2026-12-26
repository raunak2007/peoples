import json,sys,os,zlib,struct,hashlib,subprocess,urllib.request,time
from multiprocessing import Pool
B='https://cg-519a459a-0ea3-42c2-b7bc-fa1143481f74.s3-us-gov-west-1.amazonaws.com/bulk-downloads/%d/indiv%02d.zip'
SUF='REDDY PALLI PALLY PALLE NENI KUNTA KONDA GADDA PUDI BOINA BOYINA CHERLA GUNTLA GUNTA MUDI VARAPU LAPATI THOTI VARAM'.split()
P=[(s+',').encode() for s in SUF]+[b'REDDY']
def go(m):
    y,nm,off,cs,us=m; fn=f'out/{y}_{nm[-32:].replace("/","_")}.json'
    if os.path.exists(fn): return 0
    os.nice(10)
    for t in range(4):
        try:
            u=B%(y,y%100); r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={off}-{off+cs+400}'}),timeout=60)
            h=r.read(30); n,e=struct.unpack('<HH',h[26:30]); r.read(n+e); d=zlib.decompressobj(-15); tail=b''; S=set(); tot=0
            while not d.eof:
                c=r.read(1<<20)
                if not c: raise IOError('short')
                b=tail+d.decompress(c); k=b.rfind(b'\n')+1; tail=b[k:]; b=b[:k]; tot+=len(b); L=set()
                for p in P:
                    i=b.find(p)
                    while i>=0:
                        L.add(b.rfind(b'\n',0,i)+1); i=b.find(p,i+len(p))
                for a in L:
                    f=b[a:b.find(b'\n',a)].split(b'|')
                    if len(f)<13 or f[6] not in(b'IND',b'') or b',' not in f[7]: continue
                    ln,g=f[7].decode('latin1').upper().split(',',1); w=ln.split(); g=g.replace(',',' ').replace('.',' ').split()
                    if not w or not g: continue
                    s=w[-1]
                    if any(x.endswith('REDDY') for x in w): c2='R'
                    elif any(x.endswith('REDDY') for x in g): c2='M'
                    elif len(s)>=7 and any(s.endswith(q) for q in SUF): c2='T'
                    else: continue
                    S.add((c2,hashlib.sha1((s+' '+g[0]).encode()).hexdigest()[:12],f[10][:5].decode('latin1'),s if c2!='R' else 'REDDY',g[0] if c2=='R' and s=='REDDY' else ''))
            json.dump([tot,sorted(S)],open(fn,'w')); return tot
        except Exception as x: err=x; time.sleep(2)
    print('FAIL',nm,err,flush=True)
if __name__=='__main__':
    M=[m for m in json.load(open('m.json')) if 'by_date' in m[1] and m[0] in map(int,sys.argv[1:])]; t=time.time(); k=0
    with Pool(6) as p:
        for i,x in enumerate(p.imap_unordered(go,M)):
            k+=x or 0
            if i%15==0: print(i,len(M),k/1e9,round(time.time()-t),flush=True)
    print('done',round(time.time()-t))
