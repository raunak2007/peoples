from src5b import *
Q=['Franklin County Ohio auditor parcels owner','Montgomery County Pennsylvania parcels owner','St. Louis County Missouri parcels owner','Multnomah County Oregon taxlots owner','Portland Oregon taxlots owner name','Hennepin County parcels owner','Cuyahoga County parcels owner','Miami-Dade property appraiser parcels owner','Ohio statewide parcels owner','Florida statewide parcels cadastral owner']
R=['https://gis.franklincountyohio.gov/hosting/rest/services','https://gis.hennepin.us/arcgis/rest/services','https://gis.cuyahogacounty.us/server/rest/services','https://maps.stlouisco.com/hosting/rest/services','https://gisweb.miamidade.gov/arcgis/rest/services','https://www.portlandmaps.com/arcgis/rest/services/Public','https://gis.montcopa.org/arcgis/rest/services']
def fold(u): r=get(u,{'f':'json'},20); return u,[s['name'] for s in r.get('services',[])][:60],r.get('folders',str(r)[:80])
with ThreadPoolExecutor(8) as e:
    a=[e.submit(a_,q) for q in Q]; b=[e.submit(fold,u) for u in R]; U=[]
    for f in a: q,r=f.result(); print('##',q); [(print('  ',x),U.append(x[2])) for x in r]
    for f in b: print(str(f.result())[:900])
    U=sorted({re.sub(r'(Server)/\d+$',r'\1',u) for u in U if re.search('parcel|tax|cadas|owner',u,re.I)})
    print('--- owner fields'); 
    for u,r in e.map(lay,U): isinstance(r,list) and print(u,r[:3])
