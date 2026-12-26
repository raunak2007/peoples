import csv,sys,re,json
from collections import Counter,defaultdict
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split(); SS=set(S)
HK='CHAN WONG LEUNG CHEUNG CHOW LAM NG KWOK CHENG YEUNG TSANG LAU'.split(); SS|=set(HK)
P={}; bad=0; n=0
for r in csv.reader(sys.stdin):
    if len(r)<27: bad+=1; continue
    n+=1; ln,fn,nm=r[16].strip().upper(),r[17].strip().upper(),r[15].strip().upper()
    if not ln or not fn:
        if ',' in nm: ln,fn=[x.strip() for x in nm.split(',',1)]
        elif len(nm.split()) in(2,3) and 'ndividual' in r[14]: ln,fn=nm.split()[-1],' '.join(nm.split()[:-1])
    if ln not in SS or not fn or re.search(r'\b(INC|LTD|CORP|CO)\b',fn): continue
    fn=re.sub(r'[^A-Z ]','',fn.replace('-','').split(',')[0]).strip(); k=fn.replace(' ','')
    if not k: continue
    pc=re.sub(r'\W','',r[21].upper())[:6]
    P[(ln,k,pc[:3])]=(r[19].strip().upper(),r[20].strip().upper(),pc)
json.dump([list(k)+list(v) for k,v in P.items()],open(sys.argv[1],'w')); print(sys.argv[1],n,bad,len(P))
