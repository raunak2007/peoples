import subprocess,zipfile,os,sys,pandas as pd
from concurrent.futures import ProcessPoolExecutor
ST='ca ny tx fl il pa ma nj wa md va ga nc oh mi az mn mo in wi tn co or ct nv sc al la ky ok ut ia ks ar ms nm ne id wv hi nh me ri mt de sd nd ak dc vt wy'.split()
def f(s):
    o=f'st/{s}.pkl'
    if os.path.exists(o): return s,'cached'
    p=f'../dl/{s}.zip'
    try:
        if subprocess.run(['curl','-sf','-m','200','--retry','1','-o',p,f'https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip']).returncode: return s,'DOWNLOAD FAILED'
        z=zipfile.ZipFile(p); n=[x for x in z.namelist() if x.endswith('.csv')][0]; use=['PUMA','STATE','PWGTP','LANP','POBP']+[f'PWGTP{i}' for i in range(1,81)]
        t=pd.concat([c[c.LANP.isin([1970,2000,2030,2050])|c.POBP.isin([207,209,240])] for c in pd.read_csv(z.open(n),usecols=use,chunksize=200000)]); t.to_pickle(o); return s,len(t)
    finally:
        if os.path.exists(p): os.remove(p)
if __name__=='__main__':
    with ProcessPoolExecutor(4) as e: print(list(e.map(f,ST)))
