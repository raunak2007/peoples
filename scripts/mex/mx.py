import csv,json,re,numpy as np,pickle,os,sys
sys.path.insert(0,'../pb'); os.chdir('./pb')
from collections import defaultdict
import zipfile
N={f['properties']['GID_1'].split('_')[0]:f['properties']['NAME_1'] for f in json.loads((lambda z:z.read(z.namelist()[0]))(zipfile.ZipFile('MEX1.zip')))['features']}
A=defaultdict(lambda:[0,0.]); K=defaultdict(lambda:[0,0.])
for l in open('mx.csv'):
    _,c,u,f,s=l.split(','); 
    if c=='CA': continue
    us=u[:u.index('.',4)]; s=float(s)
    if c=='MX': x=K[(us,f[:f.index('.',4)])]
    else: x=A[(f,us)]
    x[0]+=1; x[1]+=s
json.dump({'N':N,'A':[[k[0],k[1],v[1]/v[0]] for k,v in A.items()],'K':[[k[0],k[1],v[1]/v[0]] for k,v in K.items()]},open('../mex/agg.json','w')); print(N,len(A),len(K))
