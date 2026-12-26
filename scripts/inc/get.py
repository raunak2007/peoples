import subprocess as sp,sys,pandas as pd,time,os
B='https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_'
L={1340,1350,1360,1380,1420,1435,1440,1450,1730,1737,1750,1765,1970,2000,2030,2050}
def rd(k,s,use,f):
    c=sp.Popen(['curl','-sf','-m','550','--retry','2',B+k+s+'.zip'],stdout=sp.PIPE); z=sp.Popen(['funzip'],stdin=c.stdout,stdout=sp.PIPE,stderr=sp.DEVNULL); c.stdout.close()
    n=0;o=[]
    for d in pd.read_csv(z.stdout,usecols=lambda x:x in use,chunksize=150000,dtype={'SERIALNO':str},low_memory=False): n+=len(d); o.append(f(d))
    z.wait(); c.wait()
    if c.returncode not in(0,23,56) or z.returncode: raise SystemExit(f'{s} {k} transfer failed {c.returncode} {z.returncode}')
    return pd.concat(o),n
s=sys.argv[1]; o=f'st/{s}.pkl'; t=time.time()
if os.path.exists(o): sys.exit()
def pf(d):
    d=d[d.RELSHIPP==20]; r=[c for c in d if c.startswith('RAC2P')]; m=d.LANP.isin(L)|d.POBP.isin([207,209,210,240])|d.ANC1P.isin([615,618,650,706,707,716,782])
    for c in r: m|=d[c].isin([38,43,44] if c.endswith('19') else [4000,4005,4015])
    return d[m]
p,n=rd('p',s,{'SERIALNO','RELSHIPP','LANP','POBP','RAC2P19','RAC2P23','RAC2P24','ANC1P','ANC2P','AGEP','SCHL','YOEP','CIT','HISP'},pf); S=set(p.SERIALNO)
W=['WGTP']+[f'WGTP{i}' for i in range(1,81)]
A=[]
def hf(d):
    q=d[d.HINCP.notna()&(d.WGTP>0)]; A.append(q[['PUMA','HINCP','ADJINC','WGTP']]); return d[d.SERIALNO.isin(S)]
h,nh=rd('h',s,{'SERIALNO','PUMA','STATE','ADJINC','HINCP','NP',*W},hf)
a=pd.concat(A); a['x']=a.HINCP*a.ADJINC/1e6; a=a.sort_values('x')
def med(g): c=g.WGTP.cumsum(); return g.x.iloc[(c>=c.iloc[-1]/2).to_numpy().argmax()]
pm=a.groupby('PUMA')[['x','WGTP']].apply(med); m=p.merge(h,on='SERIALNO'); m['pmed']=m.PUMA.map(pm); m['S']=s
m.to_pickle(o); a[['x','WGTP']].groupby((a.x//2500).clip(-4,400)).WGTP.sum().to_pickle(f'st/all_{s}.pk'); print(s,n,nh,len(p),len(m),round(time.time()-t),flush=True)
