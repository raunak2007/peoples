import zipfile,io,pandas as pd
z=zipfile.ZipFile('../dl/pca.zip'); n=[x for x in z.namelist() if x.endswith('.csv')][0]
h=pd.read_csv(z.open(n),nrows=0).columns; print([c for c in h if 'PUMA' in c or c in('LANP','POBP','STATE')])
pc=[c for c in h if c.startswith('PUMA')]; use=pc+['PWGTP','LANP','POBP','RACASN','RAC2P','RAC3P','RACCHN','ANC1P','ANC2P']+[f'PWGTP{i}' for i in range(1,81)]; use=[c for c in use if c in h]; out=[]
for c in pd.read_csv(z.open(n),usecols=use,chunksize=300000,low_memory=False):
    m=c[pc[0]].between(7300,7399); out.append(c[m&(c['LANP'].isin([1970,2000,2030,2050,1975,1960,1980,1990,2040])|c['POBP'].isin([207,209,240]))])
d=pd.concat(out); d.to_pickle('sd.pkl'); print(len(d),d.LANP.value_counts().head(8),d.groupby(pc[0]).PWGTP.agg(['size','sum']))
