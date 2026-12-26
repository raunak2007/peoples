import json,zipfile
for c in('GBR','AUT','CHE','DEU'):
    z=zipfile.ZipFile(f'g_{c}.zip'); n=[(f['properties']['NAME_2'],f['properties']['NAME_1'],f['properties']['GID_2']) for f in json.loads(z.read(z.namelist()[0]))['features']]
    print(c,[x for x in n if any(w in x[0]+x[1] for w in('London','Birmingham','Wien','Vienna','Basel','Manchester','Leeds','Hannover'))][:34])
import csv
print({r.split(',')[3] for r in open('s_TR.csv') if r[:5]=='TR,GB'}.__len__(), sorted({r.split(',')[3] for r in open('s_TR.csv') if r[:5]=='TR,GB'})[:5])
