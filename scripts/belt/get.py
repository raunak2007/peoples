import zipfile,pandas as pd
z=zipfile.ZipFile('dl/csv_pus.zip');W=['PWGTP']+[f'PWGTP{i}' for i in range(1,81)]
want=['SERIALNO','SPORDER','ST','STATE','PUMA','AGEP','SEX','MAR','CIT','YOEP','POBP','ANC1P','ANC2P','RAC1P','LANP','LANX','ENG','SCHL','PINCP','PERNP','WAGP','ADJINC','WKHP','ESR','OCCP','POVPIP','FOD1P','FER','HISP']+W
L=[1340,1350,1360,1380,1420,1435,1440,1450,1500,1540,1730,1737,1750,1765]
o=[];n=0
for f in [f for f in z.namelist() if f.lower().endswith('.csv')]:
    h=pd.read_csv(z.open(f),nrows=0).columns;u=[c for c in want if c in h];print(f,[c for c in want if c not in h])
    for c in pd.read_csv(z.open(f),usecols=u,chunksize=400000,dtype={'SERIALNO':str},low_memory=False):
        n+=len(c);lp=pd.to_numeric(c.LANP,errors='coerce');an=pd.to_numeric(c.ANC1P,errors='coerce')
        o.append(c[(pd.to_numeric(c.POBP)==210)|lp.isin(L)|(an==615)])
d=pd.concat(o);d.to_pickle('ind.pkl');print(n,len(d))
b=d[d.POBP==210];print('India-born wt',b.PWGTP.sum(),len(b));print(b.groupby(b.LANP.fillna(0)).PWGTP.agg(['sum','size']).sort_values('sum',ascending=False).head(18))
