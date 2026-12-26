import subprocess,struct,sys
def rng(u,a,b): return subprocess.run(['curl','-sL','-m','60','-r',f'{a}-{b}',u],capture_output=True).stdout
for name,i in(('gadm2','1M3XTjZG_bgzGkEZ1tJgZ6qLcuPJU5Ck4'),('zcta','13gbCdgHD-xfkogDoSzcAGKhNLHMPy8tR')):
    u=f'https://drive.usercontent.google.com/download?id={i}&export=download&confirm=t'
    h=subprocess.run(['curl','-sL','-m','60','-r','0-99','-D','-','-o','/dev/null',u],capture_output=True,text=True).stdout
    cr=[l for l in h.splitlines() if l.lower().startswith('content-range')]; print(name,cr, h.splitlines()[0])
    if not cr: continue
    n=int(cr[-1].split('/')[-1]); t=rng(u,n-200000,n-1); p=0
    while True:
        p=t.find(b'PK\x01\x02',p)
        if p<0: break
        c,uz=struct.unpack('<II',t[p+20:p+28]); ln,le=struct.unpack('<HH',t[p+28:p+32]); off=struct.unpack('<I',t[p+42:p+46])[0]; nm=t[p+46:p+46+ln].decode(errors='replace'); ex=t[p+46+ln:p+46+ln+le]
        z=[]; q=0
        while q+4<=len(ex):
            hid,sz=struct.unpack('<HH',ex[q:q+4])
            if hid==1: z=struct.unpack('<%dQ'%(sz//8),ex[q+4:q+4+sz//8*8])
            q+=4+sz
        print(nm,'comp %.2fGB'%(c/1e9),'raw',uz,'off',off,'z64',z); p+=46
