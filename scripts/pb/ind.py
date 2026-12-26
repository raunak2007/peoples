import json,zipfile,numpy as np,fit2 as G
fs=[f['properties'] for f in json.loads(zipfile.ZipFile('g41_USA.zip').read(zipfile.ZipFile('g41_USA.zip').namelist()[0]))['features']]
for st,l in(('Indiana','Marion Johnson Hendricks Hamilton Hancock Allen Lake Boone Morgan Tippecanoe'.split()),('Ohio',['Hamilton','Butler','Warren','Franklin']),('California',['Sutter','Kern']),('NewYork',['Queens'])):
    for p in fs:
        if p['NAME_1'].replace(' ','')==st and p['NAME_2'].replace(' ','') in l:
            k=('US',p['GID_2']); 
            if k in G.S:
                r=G.est(k); print(st,p['NAME_2'],[np.round(np.asarray(x,float),3).tolist() if not isinstance(x,(str,int)) else x for x in r][:4])
            else: print(st,p['NAME_2'],'no data')
