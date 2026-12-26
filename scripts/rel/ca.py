import json,urllib.request,ssl
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem'); M=json.load(open('m_98100341.json')); D=M['dimension']
for d in D[:7]:
    if len(d['member'])<30 or d['dimensionNameEn']=='Religion (25)': print(d['dimensionPositionId'],d['dimensionNameEn'],[(m['memberId'],m['memberNameEn']) for m in d['member']])
G=[(m['memberId'],m['memberNameEn']) for m in D[0]['member']]; RL={m['memberNameEn']:m['memberId'] for m in D[1]['member']}
gen=[m['memberId'] for m in D[6]['member'] if 'First' in m['memberNameEn']][0]
rel=[r for r in RL if r.startswith('Total') or r in('Hindu','Muslim','Christian','Buddhist','Sikh') or r.startswith('No religion')]
Q=[(g,r,o,f'{g[0]}.{RL[r]}.1.1.1.{o}.{gen}.0.0.0') for g in G for r in rel for o in(446,447)]
def post(b):
    q=urllib.request.Request('https://www150.statcan.gc.ca/t1/wds/rest/getDataFromCubePidCoordAndLatestNPeriods',data=json.dumps([{'productId':98100341,'coordinate':x[3],'latestN':1} for x in b]).encode(),headers={'Content-Type':'application/json','User-Agent':'Mozilla/5.0'})
    return json.load(urllib.request.urlopen(q,timeout=60,context=c))
import concurrent.futures as f
R={}; bs=[Q[i:i+100] for i in range(0,len(Q),100)]
with f.ThreadPoolExecutor(5) as x:
    for b,j in zip(bs,x.map(post,bs)):
        for o in j:
            if o['status']!='SUCCESS': continue
            o=o['object']; k=o['coordinate']; p=o['vectorDataPoint']; R[k]=p[0]['value'] if p else None
json.dump(R,open('ca.json','w')); print(len(Q),len(R))
for o,n in((447,'Bengali'),(446,'Bangladeshi')):
    print(n); T=[]
    for g in G:
        v={r:R.get(f'{g[0]}.{RL[r]}.1.1.1.{o}.{gen}.0.0.0') for r in rel}; T.append((v[rel[0]] or 0,g[1],v))
    for t in sorted(T,key=lambda t:-t[0])[:16]: print('  ',t[1],t[2])
