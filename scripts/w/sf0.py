from q import *
U='https://data.sf.gov/resource/g8m3-pdis.json'
print(get(U,{'$select':'count(*)','$where':"upper(ownership_name) like 'CHEN %'"},40), get(U,{'$select':'count(*)','$where':"upper(ownership_name) like '% CHEN'"},40))
for w in ("upper(ownership_name) like 'CHEN %'","upper(ownership_name) like '% CHEN'"): print([(x.get('ownership_name'),x.get('business_zip'),x.get('full_business_address'),x.get('dba_end_date','')[:4]) for x in get(U,{'$where':w,'$limit':12},40)])
