from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
r=get('https://data.boston.gov/api/3/action/package_show',{'id':'property-assessment'},25)
rs=[(x['name'],x['id']) for x in r.get('result',{}).get('resources',[]) if x.get('datastore_active')]; print(rs[:4])
if rs:
    rid=rs[0][1]
    q=f'''select split_part(replace("OWNER",',',' '),' ',1) s,count(*) n from "{rid}" where split_part(replace("OWNER",',',' '),' ',1) in ({",".join("'"+s+"'" for s in S)}) group by 1'''
    r=get('https://data.boston.gov/api/3/action/datastore_search_sql',{'sql':q},50)
    try: d={x['s']:int(x['n']) for x in r['result']['records']}; print('BOSTON',[d.get(s,0) for s in S])
    except Exception: print(str(r)[:300])
x=get('https://datacatalog.cookcountyil.gov/resource/3723-97qp.json',{'$limit':1,'$order':'year DESC'},40); print(str(x)[:900])
