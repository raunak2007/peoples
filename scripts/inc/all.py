import subprocess as sp,sys,pandas as pd,time,os
B='https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_'; s=sys.argv[1]; o=f'al/{s}.pkl'; t=time.time()
if os.path.exists(o): sys.exit()
def rd(k,use,f):
    c=sp.Popen(['curl','-sf','-m','550','--retry','2',B+k+s+'.zip'],stdout=sp.PIPE); z=sp.Popen(['funzip'],stdin=c.stdout,stdout=sp.PIPE,stderr=sp.DEVNULL); c.stdout.close(); O=[]
    for d in pd.read_csv(z.stdout,usecols=lambda x:x in use,chunksize=200000,dtype={'SERIALNO':str},low_memory=False): O.append(f(d))
    z.wait(); c.wait()
    if c.returncode not in(0,23,56) or z.returncode: raise SystemExit(f'{s} {k} transfer failed {c.returncode} {z.returncode}')
    return pd.concat(O)
C=['LANP','POBP','RAC1P','RAC2P19','RAC2P24','ANC1P','ANC2P','HISP','AGEP']
p=rd('p',{'SERIALNO','RELSHIPP',*C},lambda d:d[d.RELSHIPP==20].drop(columns='RELSHIPP').fillna(0).astype({c:'int16' for c in C}))
h=rd('h',{'SERIALNO','PUMA','STATE','ADJINC','HINCP','WGTP','NP'},lambda d:d[d.HINCP.notna()&(d.WGTP>0)])
h['inc']=(h.HINCP*h.ADJINC/1e6).astype('float32'); h['k']=(h.STATE*100000+h.PUMA).astype('int32')
m=p.merge(h[['SERIALNO','k','inc','WGTP','NP']],on='SERIALNO').drop(columns='SERIALNO').astype({'WGTP':'int16','NP':'int8'})
m.to_pickle(o); print(s,len(p),len(h),len(m),round(time.time()-t),flush=True)
