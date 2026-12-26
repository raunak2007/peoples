import json,urllib.request,ssl
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem'); M=json.load(open('../rel/m_98100341.json')); D=M['dimension']
G=[(m['memberId'],m['memberNameEn']) for m in D[0]['member']]; Q=[f'{g}.{r}.1.1.1.{o}.1.0.0.0' for g,_ in G for o,r in((452,1),(458,1),(527,1),(452,22),(458,22),(527,22))]
R={}
for i in range(0,len(Q),100):
    q=urllib.request.Request('https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods',data=json.dumps([{'productId':98100341,'coordinate':x,'latestN':1} for x in Q[i:i+100]]).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
    for o in json.load(urllib.request.urlopen(q,timeout=60,context=c)):
        if o['status']=='SUCCESS': o=o['object']; p=o['vectorDataPoint']; R[o['coordinate']]=p[0]['value'] if p else None
T=[(R.get(f'{g}.1.1.1.1.452.1.0.0.0') or 0,n,R.get(f'{g}.1.1.1.1.458.1.0.0.0'),R.get(f'{g}.1.1.1.1.527.1.0.0.0')) for g,n in G]
for t in sorted(T,reverse=True)[:18]: print(t)
