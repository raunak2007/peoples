import re
s=open('it00.py').read().replace("b==120","b in(129,130,131)").replace("'ITALY'","'PORTUGAL'").replace("b'051' in a or b'068' in a","b'084' in a or b'085' in a or b'086' in a").replace("it00.json","po00.json"); exec(s)
import json; R=json.load(open('po00.json')); O=['CA','NE','MW','SO','WE','PORTUGAL','ABR']
def L(n,f):
    x=[r for r in R if r[1] and f(r)]; W=sum(r[4] for r in x); print('2000',n,'tot',W,'n',sum(r[5] for r in x),{o:round(100*sum(r[4] for r in x if r[2]==o)/W) for o in O})
L('all',lambda r:1); L('25+',lambda r:r[3]>0); L('65+',lambda r:r[3]==3); L('rest 25+',lambda r:r[3]>0 and r[0]!='08101')
for pu in sorted({r[0] for r in R}): L(pu+' 25+',lambda r:r[0]==pu and r[3]>0)
L('08101 65+',lambda r:r[0]=='08101' and r[3]==3); L('08101 45-64',lambda r:r[0]=='08101' and r[3]==2)
